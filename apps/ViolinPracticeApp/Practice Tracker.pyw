import calendar
import datetime
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
import wave
from tkinter import messagebox, simpledialog, ttk

try:
    import winsound
except ImportError:
    winsound = None


def get_data_file_path():
    """Keep practice history in the user's local app data directory."""
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        raise OSError("The LOCALAPPDATA environment variable is not set.")

    data_dir = os.path.join(local_app_data, "ViolinPracticeTracker")
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, "practice_data.json")


def format_duration(seconds):
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def format_hours_mins(seconds):
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes = remainder // 60
    return f"{hours}h {minutes}m" if hours else f"{minutes}m"


class AudioEngine:
    """Generate small WAV tones for the metronome and string tuner."""

    def __init__(self):
        self._tmp_dir = tempfile.mkdtemp(prefix="violin_telemetry_")
        self._click_hi_path = os.path.join(self._tmp_dir, "click_hi.wav")
        self._click_lo_path = os.path.join(self._tmp_dir, "click_lo.wav")
        self._tone_path = os.path.join(self._tmp_dir, "tuner_tone.wav")
        self._write_wav(self._click_hi_path, 1320.0, 0.055, volume=0.8)
        self._write_wav(self._click_lo_path, 880.0, 0.055, volume=0.65)

    @staticmethod
    def _write_wav(filepath, freq, duration, volume=0.75, harmonics=False, sample_rate=44100):
        sample_count = int(sample_rate * duration)
        fade_samples = max(1, int(sample_rate * min(0.015, duration * 0.15)))
        with wave.open(filepath, "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(sample_rate)
            frames = bytearray()
            for index in range(sample_count):
                time = index / sample_rate
                if harmonics:
                    sample = (
                        0.50 * math.sin(2 * math.pi * freq * time)
                        + 0.32 * math.sin(2 * math.pi * freq * 2 * time)
                        + 0.18 * math.sin(2 * math.pi * freq * 3 * time)
                    )
                else:
                    sample = math.sin(2 * math.pi * freq * time)
                envelope = 1.0
                if index < fade_samples:
                    envelope = index / fade_samples
                elif index > sample_count - fade_samples:
                    envelope = max(0.0, (sample_count - index) / fade_samples)
                value = int(max(-32767, min(32767, sample * envelope * volume * 32767)))
                frames.extend(struct.pack("<h", value))
            file.writeframes(bytes(frames))

    def _play_file(self, filepath, loop=False):
        if winsound is not None:
            flags = winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT
            if loop:
                flags |= winsound.SND_LOOP
            try:
                winsound.PlaySound(filepath, flags)
                return
            except RuntimeError:
                pass

        def play():
            try:
                if sys.platform == "win32":
                    escaped = filepath.replace("'", "''")
                    command = (
                        f"$p = New-Object Media.SoundPlayer '{escaped}'; "
                        + ("$p.PlayLooping(); Start-Sleep -Seconds 30" if loop else "$p.PlaySync()")
                    )
                    subprocess.run(
                        ["powershell", "-NoProfile", "-Command", command],
                        creationflags=0x08000000,
                        check=False,
                    )
                elif sys.platform == "darwin":
                    subprocess.run(["afplay", filepath], check=False)
                else:
                    subprocess.run(["aplay", "-q", filepath], check=False)
            except OSError:
                pass

        threading.Thread(target=play, daemon=True).start()

    def play_click(self, accent=False):
        self._play_file(self._click_hi_path if accent else self._click_lo_path)

    def play_tone(self, freq):
        self.stop()
        cycles = max(1, round(freq * 1.5))
        self._write_wav(self._tone_path, freq, cycles / freq, volume=0.75, harmonics=True)
        self._play_file(self._tone_path, loop=True)

    def stop(self):
        if winsound is not None:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except RuntimeError:
                pass

    def cleanup(self):
        self.stop()
        for path in (self._click_hi_path, self._click_lo_path, self._tone_path):
            try:
                if os.path.exists(path):
                    os.remove(path)
            except OSError:
                pass
        try:
            os.rmdir(self._tmp_dir)
        except OSError:
            pass


class PracticeStorage:
    def __init__(self, filepath):
        self.filepath = filepath
        self.data = self._load()

    @staticmethod
    def _default_data():
        return {
            "daily_goal_seconds": 45 * 60,
            "sessions": [],
            "next_session_plan": "",
            "current_session_plan": "",
        }

    def _load(self):
        if not os.path.exists(self.filepath):
            data = self._default_data()
            self.save(data)
            return data
        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                loaded = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Practice history is not valid JSON: {error}") from error
        if not isinstance(loaded, dict):
            raise ValueError("Practice history must contain a JSON object.")

        data = self._default_data()
        try:
            goal = int(loaded.get("daily_goal_seconds", data["daily_goal_seconds"]))
        except (TypeError, ValueError):
            goal = data["daily_goal_seconds"]
        data["daily_goal_seconds"] = min(max(goal, 60), 24 * 60 * 60)
        sessions = loaded.get("sessions", [])
        if isinstance(sessions, list):
            for session in sessions:
                if not isinstance(session, dict):
                    continue
                date_text = session.get("date")
                try:
                    datetime.date.fromisoformat(date_text)
                    duration = int(session.get("duration", 0))
                except (TypeError, ValueError):
                    continue
                if duration < 1:
                    continue
                normalized = {
                    "date": date_text,
                    "start": session.get("start", "00:00:00"),
                    "end": session.get("end", "00:00:00"),
                    "duration": duration,
                }
                data["sessions"].append(normalized)
        for key in ("next_session_plan", "current_session_plan"):
            value = loaded.get(key, "")
            data[key] = value if isinstance(value, str) else ""
        return data

    def save(self, data=None):
        target = data if data is not None else self.data
        temporary_path = self.filepath + ".tmp"
        with open(temporary_path, "w", encoding="utf-8") as file:
            json.dump(target, file, ensure_ascii=False, indent=2)
        os.replace(temporary_path, self.filepath)

    def add_session(self, start_dt, end_dt):
        if end_dt <= start_dt:
            return
        current = start_dt
        while current < end_dt:
            next_midnight = datetime.datetime.combine(
                current.date() + datetime.timedelta(days=1), datetime.time.min
            )
            chunk_end = min(end_dt, next_midnight)
            duration = int((chunk_end - current).total_seconds())
            if duration > 0:
                self.data["sessions"].append(
                    {
                        "date": current.strftime("%Y-%m-%d"),
                        "start": current.strftime("%H:%M:%S"),
                        "end": chunk_end.strftime("%H:%M:%S"),
                        "duration": duration,
                    }
                )
            current = chunk_end
        self.save()

    def totals_by_date(self):
        totals = {}
        for session in self.data["sessions"]:
            day = session["date"]
            totals[day] = totals.get(day, 0) + int(session["duration"])
        return totals

    def sessions_for_date(self, date_str):
        return [session for session in self.data["sessions"] if session["date"] == date_str]

    def compute_streaks(self, live_today_secs=0):
        totals = self.totals_by_date()
        today = datetime.date.today()
        today_text = today.isoformat()
        if live_today_secs > 0:
            totals[today_text] = totals.get(today_text, 0) + live_today_secs
        active = {
            datetime.date.fromisoformat(day)
            for day, seconds in totals.items()
            if seconds > 0
        }
        best = 0
        for day in active:
            if day - datetime.timedelta(days=1) not in active:
                length = 1
                following = day + datetime.timedelta(days=1)
                while following in active:
                    length += 1
                    following += datetime.timedelta(days=1)
                best = max(best, length)
        anchor = today if today in active else today - datetime.timedelta(days=1)
        current = 0
        while anchor in active:
            current += 1
            anchor -= datetime.timedelta(days=1)
        return current, best

    def lifetime_stats(self, live_today_secs=0):
        sessions = self.data["sessions"]
        totals = self.totals_by_date()
        today_text = datetime.date.today().isoformat()
        total_seconds = sum(int(session["duration"]) for session in sessions) + live_today_secs
        session_count = len(sessions) + (1 if live_today_secs > 0 else 0)
        active_days = {day for day, seconds in totals.items() if seconds > 0}
        if live_today_secs > 0:
            active_days.add(today_text)
        days_count = len(active_days)
        longest = max(
            [int(session["duration"]) for session in sessions] + [live_today_secs],
            default=0,
        )
        return {
            "total_secs": total_seconds,
            "session_count": session_count,
            "avg_daily_secs": int(total_seconds / days_count) if days_count else 0,
            "longest_session_secs": longest,
            "practice_days": days_count,
        }


class PracticeTrackerApp:
    BG_MAIN = "#070b08"
    BG_CARD = "#0e1610"
    BG_CARD_ALT = "#131f16"
    BORDER_DIM = "#1b3322"
    NEON = "#00ff66"
    NEON_BRIGHT = "#5cff9d"
    NEON_MID = "#00b84a"
    NEON_DARK = "#0a2e18"
    TEXT_MAIN = "#e8fff0"
    TEXT_MUTED = "#7fa38b"
    DANGER = "#ff4d6d"

    def __init__(self, root):
        self.root = root
        self.root.title("Practice Tracker | Violin Telemetry")
        try:
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "violin icon.ico")
            self.root.iconbitmap(icon_path)
        except tk.TclError:
            pass
        self.root.geometry("1120x780")
        self.root.minsize(960, 680)
        self.root.configure(bg=self.BG_MAIN)

        self.storage = PracticeStorage(get_data_file_path())
        self.audio = AudioEngine()
        self.is_running = False
        self.session_start = None
        self.elapsed_current = 0
        self.cal_year = datetime.date.today().year
        self.cal_month = datetime.date.today().month
        self.selected_date_str = datetime.date.today().isoformat()

        self.metro_running = False
        self.metro_bpm = tk.IntVar(value=96)
        self.metro_beats_per_bar = tk.IntVar(value=4)
        self.metro_beat_index = 0
        self.metro_after_id = None
        self.tuner_a4 = tk.IntVar(value=440)
        self.active_string = None
        self.tuner_loop_id = None

        self._setup_styles()
        self._build_ui()
        self._set_graph_mode("weekly")
        self._refresh_all()
        self._tick()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TNotebook",
            background=self.BG_MAIN,
            borderwidth=0,
            tabmargins=[0, 0, 0, 0],
        )
        style.configure(
            "TNotebook.Tab",
            background=self.BG_CARD,
            foreground=self.TEXT_MUTED,
            padding=[20, 11],
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.NEON_DARK)],
            foreground=[("selected", self.NEON)],
        )

    def _make_card(self, parent, padx=16, pady=14):
        return tk.Frame(
            parent,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_DIM,
            highlightthickness=1,
            padx=padx,
            pady=pady,
        )

    def _label(self, parent, text, size=10, color=None, bold=False, bg=None, **kwargs):
        return tk.Label(
            parent,
            text=text,
            font=("Segoe UI", size, "bold" if bold else "normal"),
            fg=color or self.TEXT_MAIN,
            bg=bg or self.BG_CARD,
            **kwargs,
        )

    def _button(self, parent, text, command, primary=False, **kwargs):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 9, "bold"),
            fg=self.BG_MAIN if primary else self.NEON,
            bg=self.NEON if primary else self.BG_CARD_ALT,
            activeforeground=self.BG_MAIN if primary else self.NEON_BRIGHT,
            activebackground=self.NEON_BRIGHT if primary else self.NEON_DARK,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            **kwargs,
        )

    def _build_ui(self):
        header = tk.Frame(self.root, bg=self.BG_MAIN, padx=24, pady=14)
        header.pack(fill="x")
        brand = tk.Frame(header, bg=self.BG_MAIN)
        brand.pack(side="left")
        self._label(brand, "PRACTICE TRACKER", 20, self.NEON, True, self.BG_MAIN).pack(anchor="w")
        self._label(
            brand,
            "VIOLIN SESSION LOG  •  LOCAL TELEMETRY",
            9,
            self.TEXT_MUTED,
            True,
            self.BG_MAIN,
        ).pack(anchor="w")

        right = tk.Frame(header, bg=self.BG_MAIN)
        right.pack(side="right")
        self.status_dot = self._label(
            right,
            "● STANDBY",
            9,
            self.TEXT_MUTED,
            True,
            self.BG_CARD,
            padx=12,
            pady=7,
            highlightbackground=self.BORDER_DIM,
            highlightthickness=1,
        )
        self.status_dot.pack(side="left", padx=(0, 9))
        self._button(right, "Set Daily Goal", self._set_daily_goal).pack(side="left")

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        self.home_tab = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.calendar_tab = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.stats_tab = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.metronome_tab = tk.Frame(self.notebook, bg=self.BG_MAIN)
        self.tuner_tab = tk.Frame(self.notebook, bg=self.BG_MAIN)
        for tab, title in (
            (self.home_tab, "  OVERVIEW  "),
            (self.calendar_tab, "  CALENDAR  "),
            (self.stats_tab, "  INSIGHTS  "),
            (self.metronome_tab, "  METRONOME  "),
            (self.tuner_tab, "  TUNER  "),
        ):
            self.notebook.add(tab, text=title)
        self.notebook.bind("<<NotebookTabChanged>>", lambda _event: self._refresh_all())

        self._build_home_tab()
        self._build_calendar_tab()
        self._build_stats_tab()
        self._build_metronome_tab()
        self._build_tuner_tab()

    def _build_home_tab(self):
        pad = tk.Frame(self.home_tab, bg=self.BG_MAIN, padx=8, pady=12)
        pad.pack(fill="both", expand=True)
        top = tk.Frame(pad, bg=self.BG_MAIN)
        top.pack(fill="x", pady=(0, 12))
        top.columnconfigure(0, weight=3)
        top.columnconfigure(1, weight=2)

        timer = self._make_card(top, 22, 16)
        timer.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self._label(timer, "YOUR SESSION", 10, self.TEXT_MUTED, True).pack(anchor="w")
        self.live_timer_lbl = self._label(timer, "00:00:00", 42, self.NEON, True)
        self.live_timer_lbl.pack(anchor="w", pady=(2, 4))
        self.toggle_btn = self._button(timer, "▶  START PRACTICE", self._toggle_timer, primary=True)
        self.toggle_btn.pack(anchor="w")

        today = self._make_card(top, 20, 16)
        today.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self._label(today, "TODAY'S PRACTICE", 10, self.TEXT_MUTED, True).pack(anchor="w")
        self.today_total_lbl = self._label(today, "00:00:00", 28, self.TEXT_MAIN, True)
        self.today_total_lbl.pack(anchor="w", pady=(3, 0))
        self.goal_lbl = self._label(today, "Daily Goal: 45m (0%)", 10, self.NEON_MID, True)
        self.goal_lbl.pack(anchor="w", pady=(0, 8))
        self.goal_canvas = tk.Canvas(
            today,
            height=14,
            bg=self.BG_CARD_ALT,
            highlightbackground=self.BORDER_DIM,
            highlightthickness=1,
        )
        self.goal_canvas.pack(fill="x")
        self.goal_canvas.bind("<Configure>", lambda _event: self._draw_goal_bar())

        metric_row = tk.Frame(pad, bg=self.BG_MAIN)
        metric_row.pack(fill="x", pady=(0, 12))
        self.quick_cards = {}
        specs = (
            ("current_streak", "CURRENT STREAK", "0 days"),
            ("best_streak", "BEST STREAK", "0 days"),
            ("today_sessions", "TODAY'S SESSIONS", "0"),
            ("week_total", "THIS WEEK", "0m"),
        )
        for index, (key, heading, initial) in enumerate(specs):
            metric_row.columnconfigure(index, weight=1)
            card = self._make_card(metric_row, 14, 11)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 6, 0 if index == 3 else 6))
            self._label(card, heading, 8, self.TEXT_MUTED, True).pack(anchor="w")
            value = self._label(card, initial, 17, self.NEON if "streak" in key else self.TEXT_MAIN, True)
            value.pack(anchor="w", pady=(3, 0))
            self.quick_cards[key] = value

        plans = self._make_card(pad, 16, 11)
        plans.pack(fill="x", pady=(0, 12))
        plans.columnconfigure(0, weight=1)
        plans.columnconfigure(1, weight=2)
        current = tk.Frame(plans, bg=self.BG_CARD)
        current.grid(row=0, column=0, sticky="nsew", padx=(0, 18))
        self._label(current, "CURRENT SESSION FOCUS", 8, self.TEXT_MUTED, True).pack(anchor="w", pady=(0, 6))
        self.current_plan_lbl = self._label(
            current,
            self.storage.data["current_session_plan"] or "NO FOCUS SET",
            10,
            self.NEON_BRIGHT if self.storage.data["current_session_plan"] else self.TEXT_MUTED,
            wraplength=290,
            justify="left",
            anchor="nw",
        )
        self.current_plan_lbl.pack(fill="both", expand=True, anchor="w")

        next_plan = tk.Frame(plans, bg=self.BG_CARD)
        next_plan.grid(row=0, column=1, sticky="nsew")
        header = tk.Frame(next_plan, bg=self.BG_CARD)
        header.pack(fill="x", pady=(0, 6))
        self._label(header, "NEXT SESSION PLAN", 8, self.NEON, True).pack(side="left")
        self.plan_saved_lbl = self._label(header, "SAVED", 8, self.TEXT_MUTED, True)
        self.plan_saved_lbl.pack(side="right", padx=(8, 0))
        self._button(header, "SAVE PLAN", self._save_next_session_plan).pack(side="right")
        self.next_plan_text = tk.Text(
            next_plan,
            height=3,
            wrap="word",
            font=("Segoe UI", 10),
            fg=self.TEXT_MAIN,
            bg=self.BG_CARD_ALT,
            insertbackground=self.NEON,
            selectbackground=self.NEON_DARK,
            relief="flat",
            padx=9,
            pady=7,
            highlightbackground=self.BORDER_DIM,
            highlightthickness=1,
            undo=True,
        )
        self.next_plan_text.pack(fill="x")
        self.next_plan_text.insert("1.0", self.storage.data["next_session_plan"])
        self.next_plan_text.bind("<KeyRelease>", self._mark_plan_unsaved)

        graph = self._make_card(pad, 16, 12)
        graph.pack(fill="both", expand=True)
        graph_header = tk.Frame(graph, bg=self.BG_CARD)
        graph_header.pack(fill="x", pady=(0, 8))
        self._label(graph_header, "PRACTICE TELEMETRY GRAPH", 9, self.TEXT_MUTED, True).pack(side="left")
        controls = tk.Frame(graph_header, bg=self.BG_CARD)
        controls.pack(side="right")
        self.weekly_btn = self._button(controls, "Weekly (7d)", lambda: self._set_graph_mode("weekly"))
        self.weekly_btn.pack(side="left", padx=(0, 6))
        self.monthly_btn = self._button(controls, "Monthly (30d)", lambda: self._set_graph_mode("monthly"))
        self.monthly_btn.pack(side="left")
        self.graph_canvas = tk.Canvas(
            graph,
            bg=self.BG_CARD_ALT,
            highlightbackground=self.BORDER_DIM,
            highlightthickness=1,
            height=155,
        )
        self.graph_canvas.pack(fill="both", expand=True)
        self.graph_canvas.bind("<Configure>", lambda _event: self._draw_graph())

    def _build_calendar_tab(self):
        pad = tk.Frame(self.calendar_tab, bg=self.BG_MAIN, padx=8, pady=12)
        pad.pack(fill="both", expand=True)
        pad.columnconfigure(0, weight=3)
        pad.columnconfigure(1, weight=2)
        pad.rowconfigure(0, weight=1)

        cal_card = self._make_card(pad, 20, 17)
        cal_card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        navigation = tk.Frame(cal_card, bg=self.BG_CARD)
        navigation.pack(fill="x", pady=(0, 12))
        self._button(navigation, "◀", lambda: self._shift_month(-1)).pack(side="left")
        self.cal_title_lbl = self._label(navigation, "", 14, self.TEXT_MAIN, True)
        self.cal_title_lbl.pack(side="left", expand=True)
        self._button(navigation, "▶", lambda: self._shift_month(1)).pack(side="right")
        self.cal_grid_frame = tk.Frame(cal_card, bg=self.BG_CARD)
        self.cal_grid_frame.pack(fill="both", expand=True)
        self._label(
            cal_card,
            "Shaded days have logged practice. Select a date to view its sessions.",
            9,
            self.TEXT_MUTED,
        ).pack(anchor="w", pady=(10, 0))

        detail = self._make_card(pad, 19, 17)
        detail.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self._label(detail, "PRACTICE DETAILS", 9, self.TEXT_MUTED, True).pack(anchor="w")
        self.selected_date_lbl = self._label(detail, "", 15, self.NEON, True)
        self.selected_date_lbl.pack(anchor="w", pady=(2, 0))
        self.selected_total_lbl = self._label(detail, "", 11, self.TEXT_MAIN, True)
        self.selected_total_lbl.pack(anchor="w", pady=(3, 8))
        list_wrap = tk.Frame(detail, bg=self.BG_CARD_ALT)
        list_wrap.pack(fill="both", expand=True)
        self.session_list = tk.Listbox(
            list_wrap,
            bg=self.BG_CARD_ALT,
            fg=self.TEXT_MAIN,
            selectbackground=self.NEON_DARK,
            selectforeground=self.NEON,
            font=("Consolas", 9),
            relief="flat",
            highlightbackground=self.BORDER_DIM,
            highlightthickness=1,
        )
        self.session_list.pack(fill="both", expand=True)

    def _build_stats_tab(self):
        pad = tk.Frame(self.stats_tab, bg=self.BG_MAIN, padx=8, pady=12)
        pad.pack(fill="both", expand=True)
        self._label(pad, "LIFETIME VIOLIN TELEMETRY", 11, self.NEON, True, self.BG_MAIN).pack(
            anchor="w", pady=(0, 12)
        )
        grid = tk.Frame(pad, bg=self.BG_MAIN)
        grid.pack(fill="x")
        self.stat_boxes = {}
        cards = (
            ("total_secs", "TOTAL HOURS PRACTICED", "00:00:00"),
            ("session_count", "SESSIONS COMPLETED", "0"),
            ("avg_daily_secs", "AVG DAILY PRACTICE", "00:00:00"),
            ("longest_session_secs", "LONGEST SINGLE SESSION", "00:00:00"),
            ("practice_days", "TOTAL PRACTICE DAYS", "0"),
        )
        for index, (key, title, initial) in enumerate(cards):
            row, column = divmod(index, 3)
            grid.columnconfigure(column, weight=1)
            card = self._make_card(grid, 20, 17)
            card.grid(row=row, column=column, sticky="nsew", padx=6, pady=6)
            self._label(card, title, 8, self.TEXT_MUTED, True).pack(anchor="w")
            value = self._label(card, initial, 23, self.NEON if index == 0 else self.TEXT_MAIN, True)
            value.pack(anchor="w", pady=(5, 0))
            self.stat_boxes[key] = value

    def _build_metronome_tab(self):
        pad = tk.Frame(self.metronome_tab, bg=self.BG_MAIN, padx=8, pady=12)
        pad.pack(fill="both", expand=True)
        card = self._make_card(pad, 28, 22)
        card.pack(fill="both", expand=True)
        self._label(card, "PRECISION METRONOME  •  TEMPO TELEMETRY", 10, self.TEXT_MUTED, True).pack(
            anchor="w"
        )
        tempo = tk.Frame(card, bg=self.BG_CARD)
        tempo.pack(fill="x", pady=(20, 10))
        self.bpm_label = self._label(tempo, "96", 46, self.NEON, True)
        self.bpm_label.pack(side="left")
        self._label(tempo, " BPM", 12, self.TEXT_MUTED, True).pack(side="left", pady=(18, 0))
        self.tempo_marking_lbl = self._label(tempo, "ANDANTE", 12, self.TEXT_MAIN, True)
        self.tempo_marking_lbl.pack(side="right", pady=(16, 0))
        self.bpm_scale = tk.Scale(
            card,
            from_=40,
            to=220,
            orient="horizontal",
            variable=self.metro_bpm,
            command=self._on_bpm_slide,
            showvalue=False,
            length=680,
            troughcolor=self.BG_CARD_ALT,
            activebackground=self.NEON_BRIGHT,
            highlightthickness=0,
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            sliderrelief="flat",
        )
        self.bpm_scale.pack(fill="x")
        quick = tk.Frame(card, bg=self.BG_CARD)
        quick.pack(fill="x", pady=(8, 20))
        for bpm in (60, 72, 80, 96, 108, 120, 144):
            self._button(quick, str(bpm), lambda value=bpm: self._set_bpm(value)).pack(
                side="left", padx=(0, 6)
            )
        self._label(card, "BEATS PER BAR", 9, self.TEXT_MUTED, True).pack(anchor="w")
        signatures = tk.Frame(card, bg=self.BG_CARD)
        signatures.pack(fill="x", pady=(8, 14))
        self.sig_buttons = {}
        for beats in range(2, 8):
            button = self._button(
                signatures, str(beats), lambda value=beats: self._set_beats_per_bar(value)
            )
            button.pack(side="left", padx=(0, 7))
            self.sig_buttons[beats] = button
        self.beat_dots_frame = tk.Frame(card, bg=self.BG_CARD, pady=16)
        self.beat_dots_frame.pack()
        self._rebuild_beat_dots()
        self.metro_btn = self._button(
            card, "▶  START METRONOME", self._toggle_metronome, primary=True
        )
        self.metro_btn.pack(pady=(4, 0))
        self._update_sig_buttons()

    def _build_tuner_tab(self):
        pad = tk.Frame(self.tuner_tab, bg=self.BG_MAIN, padx=8, pady=12)
        pad.pack(fill="both", expand=True)
        card = self._make_card(pad, 24, 20)
        card.pack(fill="both", expand=True)
        self._label(
            card,
            "ARPEGGIO TUNING CIRCLE  •  CLICK A STRING TO PLAY REFERENCE TONE",
            10,
            self.TEXT_MUTED,
            True,
        ).pack(anchor="w")
        controls = tk.Frame(card, bg=self.BG_CARD)
        controls.pack(fill="x", pady=(12, 4))
        self._label(controls, "A4 PITCH:", 9, self.TEXT_MUTED, True).pack(side="left")
        self.a4_scale = tk.Scale(
            controls,
            from_=432,
            to=448,
            orient="horizontal",
            variable=self.tuner_a4,
            command=self._set_tuner_a4,
            showvalue=True,
            length=230,
            troughcolor=self.BG_CARD_ALT,
            activebackground=self.NEON_BRIGHT,
            highlightthickness=0,
            bg=self.BG_CARD,
            fg=self.TEXT_MAIN,
        )
        self.a4_scale.pack(side="left", padx=(10, 0))
        self.tuner_status_lbl = self._label(
            controls, "STANDBY  •  SELECT G3, D4, A4, OR E5", 9, self.TEXT_MUTED, True
        )
        self.tuner_status_lbl.pack(side="right")
        self.tuner_canvas = tk.Canvas(
            card,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_DIM,
            highlightthickness=1,
            height=400,
        )
        self.tuner_canvas.pack(fill="both", expand=True, pady=(8, 0))
        self.tuner_canvas.bind("<Configure>", lambda _event: self._draw_tuner_circle())
        self.tuner_canvas.bind("<Button-1>", self._on_tuner_click)

    def _mark_plan_unsaved(self, _event=None):
        self.plan_saved_lbl.config(text="UNSAVED", fg=self.DANGER)

    def _save_next_session_plan(self):
        self.storage.data["next_session_plan"] = self.next_plan_text.get("1.0", "end-1c").strip()
        try:
            self.storage.save()
        except OSError as error:
            messagebox.showerror("Could not save plan", str(error), parent=self.root)
            return
        self.plan_saved_lbl.config(text="SAVED", fg=self.TEXT_MUTED)

    def _toggle_timer(self):
        now = datetime.datetime.now()
        if not self.is_running:
            self.is_running = True
            self.session_start = now
            self.elapsed_current = 0
            self.storage.data["current_session_plan"] = (
                self.storage.data["next_session_plan"].strip()
            )
            self.storage.data["next_session_plan"] = ""
            self.next_plan_text.delete("1.0", tk.END)
            try:
                self.storage.save()
            except OSError as error:
                self.is_running = False
                self.session_start = None
                messagebox.showerror("Could not start session", str(error), parent=self.root)
                return
            self.current_plan_lbl.config(
                text=self.storage.data["current_session_plan"] or "NO FOCUS SET",
                fg=self.NEON_BRIGHT
                if self.storage.data["current_session_plan"]
                else self.TEXT_MUTED,
            )
            self.plan_saved_lbl.config(text="SAVED", fg=self.TEXT_MUTED)
            self.toggle_btn.config(text="■  STOP & SAVE SESSION", bg=self.DANGER)
            self.status_dot.config(text="● SESSION LIVE", fg=self.NEON, bg=self.NEON_DARK)
            return

        start = self.session_start
        self.is_running = False
        self.session_start = None
        self.elapsed_current = 0
        self.toggle_btn.config(text="▶  START PRACTICE", bg=self.NEON)
        self.status_dot.config(text="● STANDBY", fg=self.TEXT_MUTED, bg=self.BG_CARD)
        if start is not None:
            try:
                self.storage.add_session(start, now)
                self.storage.data["current_session_plan"] = ""
                self.storage.save()
            except OSError as error:
                messagebox.showerror("Could not save session", str(error), parent=self.root)
        self.current_plan_lbl.config(text="NO FOCUS SET", fg=self.TEXT_MUTED)
        self._refresh_all()

    def _tick(self):
        if self.is_running and self.session_start is not None:
            self.elapsed_current = max(
                0, int((datetime.datetime.now() - self.session_start).total_seconds())
            )
            self.live_timer_lbl.config(text=format_duration(self.elapsed_current))
        self._refresh_live_metrics()
        self._tick_after_id = self.root.after(500 if self.is_running else 1000, self._tick)

    def _live_today_seconds(self):
        if not self.is_running or self.session_start is None:
            return 0
        now = datetime.datetime.now()
        midnight = datetime.datetime.combine(now.date(), datetime.time.min)
        start_today = max(self.session_start, midnight)
        return max(0, int((now - start_today).total_seconds()))

    def _refresh_live_metrics(self):
        today_text = datetime.date.today().isoformat()
        live_seconds = self._live_today_seconds()
        totals = self.storage.totals_by_date()
        today_seconds = totals.get(today_text, 0) + live_seconds
        goal = self.storage.data["daily_goal_seconds"]
        ratio = min(1.0, today_seconds / goal) if goal > 0 else 0
        self.today_total_lbl.config(text=format_duration(today_seconds))
        self.goal_lbl.config(
            text=f"Daily Goal: {format_hours_mins(goal)} ({int(ratio * 100)}%)"
        )
        self._draw_goal_bar(ratio)
        current_streak, best_streak = self.storage.compute_streaks(live_seconds)
        self.quick_cards["current_streak"].config(
            text=f"{current_streak} {'day' if current_streak == 1 else 'days'}"
        )
        self.quick_cards["best_streak"].config(
            text=f"{best_streak} {'day' if best_streak == 1 else 'days'}"
        )
        self.quick_cards["today_sessions"].config(
            text=str(len(self.storage.sessions_for_date(today_text)) + (1 if live_seconds else 0))
        )
        week_start = datetime.date.today() - datetime.timedelta(days=datetime.date.today().weekday())
        week_seconds = sum(
            seconds
            for day, seconds in totals.items()
            if datetime.date.fromisoformat(day) >= week_start
        ) + live_seconds
        self.quick_cards["week_total"].config(text=format_hours_mins(week_seconds))
        if hasattr(self, "graph_canvas"):
            self._draw_graph()
        self._refresh_stats_values(live_seconds)

    def _refresh_stats_values(self, live_seconds):
        stats = self.storage.lifetime_stats(live_seconds)
        self.stat_boxes["total_secs"].config(text=format_duration(stats["total_secs"]))
        self.stat_boxes["session_count"].config(text=str(stats["session_count"]))
        self.stat_boxes["avg_daily_secs"].config(text=format_hours_mins(stats["avg_daily_secs"]))
        self.stat_boxes["longest_session_secs"].config(
            text=format_duration(stats["longest_session_secs"])
        )
        self.stat_boxes["practice_days"].config(text=str(stats["practice_days"]))

    def _refresh_all(self):
        if not hasattr(self, "quick_cards"):
            return
        self._refresh_live_metrics()
        self._render_calendar()
        self._render_day_details()

    def _draw_goal_bar(self, ratio=None):
        if not hasattr(self, "goal_canvas"):
            return
        if ratio is None:
            today_text = datetime.date.today().isoformat()
            seconds = self.storage.totals_by_date().get(today_text, 0) + self._live_today_seconds()
            goal = self.storage.data["daily_goal_seconds"]
            ratio = min(1.0, seconds / goal) if goal else 0
        canvas = self.goal_canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 4:
            return
        fill_width = int(width * max(0, min(1, ratio)))
        if fill_width:
            canvas.create_rectangle(1, 1, fill_width, height - 1, fill=self.NEON, outline="")

    def _set_daily_goal(self):
        minutes = simpledialog.askinteger(
            "Daily Practice Goal",
            "Enter your daily practice goal in minutes:",
            initialvalue=max(1, self.storage.data["daily_goal_seconds"] // 60),
            minvalue=1,
            maxvalue=1440,
            parent=self.root,
        )
        if minutes is None:
            return
        self.storage.data["daily_goal_seconds"] = minutes * 60
        try:
            self.storage.save()
        except OSError as error:
            messagebox.showerror("Could not save goal", str(error), parent=self.root)
            return
        self._refresh_all()

    def _set_graph_mode(self, mode):
        if mode not in ("weekly", "monthly"):
            raise ValueError("Graph mode must be weekly or monthly.")
        self.graph_mode = mode
        for button, selected in ((self.weekly_btn, mode == "weekly"), (self.monthly_btn, mode == "monthly")):
            button.config(
                fg=self.BG_MAIN if selected else self.NEON,
                bg=self.NEON if selected else self.BG_CARD_ALT,
            )
        self._draw_graph()

    def _draw_graph(self):
        if not hasattr(self, "graph_canvas"):
            return
        canvas = self.graph_canvas
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 30 or height < 30:
            return
        count = 7 if self.graph_mode == "weekly" else 30
        today = datetime.date.today()
        dates = [today - datetime.timedelta(days=offset) for offset in range(count - 1, -1, -1)]
        totals = self.storage.totals_by_date()
        live = self._live_today_seconds()
        values = [totals.get(day.isoformat(), 0) + (live if day == today else 0) for day in dates]
        goal = max(1, self.storage.data["daily_goal_seconds"])
        maximum = max([goal] + values)
        scale_max = max(300, math.ceil((maximum * 1.1) / 300) * 300)
        left, right, top, bottom = 58, width - 18, 20, height - 42
        plot_width = right - left
        plot_height = bottom - top
        if plot_width <= 0 or plot_height <= 0:
            return

        for step in range(5):
            ratio = step / 4
            y = bottom - plot_height * ratio
            seconds = int(scale_max * ratio)
            canvas.create_line(left, y, right, y, fill=self.BORDER_DIM, dash=(2, 4))
            canvas.create_text(
                left - 7,
                y,
                text=format_hours_mins(seconds),
                anchor="e",
                fill=self.TEXT_MUTED,
                font=("Consolas", 8),
            )
        canvas.create_line(left, top, left, bottom, fill=self.BORDER_DIM)
        canvas.create_line(left, bottom, right, bottom, fill=self.BORDER_DIM)

        slot = plot_width / count
        bar_width = max(3, min(22, slot * (0.62 if count == 7 else 0.68)))
        for index, (day, seconds) in enumerate(zip(dates, values)):
            center = left + slot * (index + 0.5)
            bar_height = plot_height * seconds / scale_max
            if seconds:
                canvas.create_rectangle(
                    center - bar_width / 2,
                    bottom - bar_height,
                    center + bar_width / 2,
                    bottom,
                    fill=self.NEON if day == today else self.NEON_MID,
                    outline="",
                )
            if count == 7 or index % 5 == 0 or index == count - 1:
                label = day.strftime("%a") if count == 7 else day.strftime("%m/%d")
                canvas.create_line(center, bottom, center, bottom + 4, fill=self.BORDER_DIM)
                canvas.create_text(
                    center,
                    height - 15,
                    text=label,
                    fill=self.TEXT_MUTED,
                    font=("Consolas", 8),
                )

        goal_y = bottom - plot_height * goal / scale_max
        canvas.create_line(
            left,
            goal_y,
            right,
            goal_y,
            fill=self.DANGER,
            width=2,
            dash=(7, 4),
        )
        goal_label_y = goal_y + 10 if goal_y < top + 18 else goal_y - 8
        canvas.create_text(
            right - 4,
            goal_label_y,
            text=f"DAILY GOAL {format_hours_mins(goal)}",
            anchor="e",
            fill=self.DANGER,
            font=("Segoe UI", 8, "bold"),
        )

    def _shift_month(self, delta):
        month_index = self.cal_year * 12 + self.cal_month - 1 + delta
        self.cal_year, month_zero = divmod(month_index, 12)
        self.cal_month = month_zero + 1
        self.selected_date_str = datetime.date(self.cal_year, self.cal_month, 1).isoformat()
        self._render_calendar()
        self._render_day_details()

    def _select_date(self, date_str):
        self.selected_date_str = date_str
        self._render_calendar()
        self._render_day_details()

    def _render_calendar(self):
        if not hasattr(self, "cal_grid_frame"):
            return
        for child in self.cal_grid_frame.winfo_children():
            child.destroy()
        self.cal_title_lbl.config(text=f"{calendar.month_name[self.cal_month]} {self.cal_year}")
        day_names = ("S", "M", "T", "W", "T", "F", "S")
        for column, name in enumerate(day_names):
            self.cal_grid_frame.columnconfigure(column, weight=1)
            self._label(
                self.cal_grid_frame, name, 8, self.TEXT_MUTED, True, width=4
            ).grid(row=0, column=column, sticky="ew", pady=(0, 5))
        totals = self.storage.totals_by_date()
        goal = self.storage.data["daily_goal_seconds"]
        weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(self.cal_year, self.cal_month)
        for row, week in enumerate(weeks, start=1):
            self.cal_grid_frame.rowconfigure(row, weight=1)
            for column, day_number in enumerate(week):
                if day_number == 0:
                    tk.Frame(self.cal_grid_frame, bg=self.BG_CARD).grid(
                        row=row, column=column, sticky="nsew", padx=2, pady=2
                    )
                    continue
                date_str = f"{self.cal_year:04d}-{self.cal_month:02d}-{day_number:02d}"
                seconds = totals.get(date_str, 0)
                if seconds:
                    intensity = min(1.0, seconds / max(1, goal))
                    bg = self.NEON_DARK if intensity < 1 else "#145a31"
                    fg = self.NEON_BRIGHT
                else:
                    bg, fg = self.BG_CARD_ALT, self.TEXT_MUTED
                if date_str == self.selected_date_str:
                    bg, fg = self.NEON, self.BG_MAIN
                button = tk.Button(
                    self.cal_grid_frame,
                    text=f"{day_number:02d}",
                    command=lambda value=date_str: self._select_date(value),
                    font=("Segoe UI", 10, "bold"),
                    fg=fg,
                    bg=bg,
                    activeforeground=self.BG_MAIN,
                    activebackground=self.NEON_BRIGHT,
                    relief="flat",
                    cursor="hand2",
                )
                button.grid(row=row, column=column, sticky="nsew", padx=2, pady=2, ipady=7)

    def _render_day_details(self):
        if not hasattr(self, "session_list"):
            return
        selected = datetime.date.fromisoformat(self.selected_date_str)
        self.selected_date_lbl.config(text=selected.strftime("%A, %B %d, %Y"))
        sessions = self.storage.sessions_for_date(self.selected_date_str)
        total = sum(int(session["duration"]) for session in sessions)
        self.selected_total_lbl.config(text=f"Total: {format_duration(total)}")
        self.session_list.delete(0, tk.END)
        if not sessions:
            self.session_list.insert(tk.END, "No sessions logged for this date.")
            return
        for session in sessions:
            self.session_list.insert(
                tk.END,
                f"{session.get('start', '--:--:--')} – {session.get('end', '--:--:--')}   "
                f"{format_duration(session['duration'])}",
            )

    def _tempo_marking(self, bpm):
        if bpm < 60:
            return "LARGO"
        if bpm < 76:
            return "ADAGIO"
        if bpm < 108:
            return "ANDANTE"
        if bpm < 120:
            return "MODERATO"
        if bpm < 156:
            return "ALLEGRETTO"
        if bpm < 176:
            return "ALLEGRO"
        return "PRESTO"

    def _on_bpm_slide(self, value):
        bpm = int(float(value))
        self.bpm_label.config(text=str(bpm))
        self.tempo_marking_lbl.config(text=self._tempo_marking(bpm))

    def _set_bpm(self, bpm):
        self.metro_bpm.set(bpm)
        self._on_bpm_slide(bpm)

    def _set_beats_per_bar(self, beats):
        self.metro_beats_per_bar.set(beats)
        self.metro_beat_index = 0
        self._update_sig_buttons()
        self._rebuild_beat_dots()

    def _update_sig_buttons(self):
        if not hasattr(self, "sig_buttons"):
            return
        selected = self.metro_beats_per_bar.get()
        for beats, button in self.sig_buttons.items():
            button.config(
                fg=self.BG_MAIN if beats == selected else self.NEON,
                bg=self.NEON if beats == selected else self.BG_CARD_ALT,
            )

    def _rebuild_beat_dots(self):
        if not hasattr(self, "beat_dots_frame"):
            return
        for child in self.beat_dots_frame.winfo_children():
            child.destroy()
        self.beat_dots = []
        for index in range(self.metro_beats_per_bar.get()):
            dot = self._label(self.beat_dots_frame, "●", 20, self.BORDER_DIM)
            dot.pack(side="left", padx=9)
            self.beat_dots.append(dot)

    def _toggle_metronome(self):
        if self.metro_running:
            self._stop_metronome()
            return
        self.metro_running = True
        self.metro_beat_index = 0
        self.metro_btn.config(text="■  STOP METRONOME", bg=self.DANGER, fg="#ffffff")
        self._metro_step()

    def _stop_metronome(self):
        self.metro_running = False
        if self.metro_after_id is not None:
            self.root.after_cancel(self.metro_after_id)
            self.metro_after_id = None
        self.audio.stop()
        self.metro_btn.config(text="▶  START METRONOME", bg=self.NEON, fg=self.BG_MAIN)
        for dot in getattr(self, "beat_dots", []):
            dot.config(fg=self.BORDER_DIM)

    def _metro_step(self):
        if not self.metro_running:
            return
        count = self.metro_beats_per_bar.get()
        index = self.metro_beat_index % count
        self.audio.play_click(accent=index == 0)
        for dot_index, dot in enumerate(self.beat_dots):
            dot.config(fg=self.NEON if dot_index == index else self.BORDER_DIM)
        self.metro_beat_index += 1
        delay = max(25, int(60000 / max(1, self.metro_bpm.get())))
        self.metro_after_id = self.root.after(delay, self._metro_step)

    def _string_frequencies(self):
        a4 = self.tuner_a4.get()
        ratio = a4 / 440.0
        return {
            "G": 196.00 * ratio,
            "D": 293.66 * ratio,
            "A": float(a4),
            "E": 659.26 * ratio,
        }

    def _set_tuner_a4(self, _value):
        self._draw_tuner_circle()

    def _draw_tuner_circle(self):
        if not hasattr(self, "tuner_canvas"):
            return
        canvas = self.tuner_canvas
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 30 or height < 30:
            return
        center_x, center_y = width / 2, height / 2
        radius = min(width, height) * 0.31
        node_radius = max(36, min(48, radius * 0.36))
        canvas.create_oval(
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius,
            outline=self.BORDER_DIM,
            width=2,
        )
        positions = {"G": 180, "D": 270, "A": 0, "E": 90}
        self.tuner_node_bounds = {}
        for key, angle in positions.items():
            radians = math.radians(angle)
            x = center_x + math.cos(radians) * radius
            y = center_y - math.sin(radians) * radius
            active = self.active_string == key
            fill = self.NEON if active else self.BG_CARD_ALT
            text_color = self.BG_MAIN if active else self.NEON_BRIGHT
            canvas.create_oval(
                x - node_radius, y - node_radius, x + node_radius, y + node_radius,
                fill=fill, outline=self.NEON_MID if not active else self.NEON, width=2,
            )
            canvas.create_text(
                x, y - 9, text=key, fill=text_color, font=("Segoe UI", 19, "bold")
            )
            frequency = self._string_frequencies()[key]
            canvas.create_text(
                x, y + 16, text=f"{frequency:.1f} Hz", fill=text_color, font=("Consolas", 8)
            )
            self.tuner_node_bounds[key] = (x, y, node_radius)
        canvas.create_text(
            center_x,
            center_y,
            text=f"A4 = {self.tuner_a4.get()} Hz",
            fill=self.TEXT_MUTED,
            font=("Segoe UI", 10, "bold"),
        )
        canvas.create_text(
            center_x,
            center_y + 20,
            text="G3     D4     A4     E5",
            fill=self.TEXT_MUTED,
            font=("Segoe UI", 8),
        )

    def _on_tuner_click(self, event):
        for key, (x, y, radius) in getattr(self, "tuner_node_bounds", {}).items():
            if math.hypot(event.x - x, event.y - y) <= radius:
                if self.active_string == key:
                    self._stop_tuner_tone()
                else:
                    self._play_string_note(key)
                return
        self._stop_tuner_tone()

    def _play_string_note(self, string_key):
        if self.active_string == string_key:
            self._stop_tuner_tone()
            return
        self.audio.stop()
        self.active_string = string_key
        frequency = self._string_frequencies()[string_key]
        self.tuner_status_lbl.config(
            text=f"● PLAYING {string_key}  ({frequency:.2f} Hz)  •  CLICK AGAIN OR STOP TO MUTE",
            fg=self.NEON,
        )
        self.audio.play_tone(frequency)
        self._draw_tuner_circle()

    def _stop_tuner_tone(self, clear_state=True):
        self.audio.stop()
        if clear_state:
            self.active_string = None
            self.tuner_status_lbl.config(
                text="STANDBY  •  SELECT G3, D4, A4, OR E5", fg=self.TEXT_MUTED
            )
            self._draw_tuner_circle()

    def _on_close(self):
        if self.is_running:
            save = messagebox.askyesno(
                "Active Session",
                "A practice session is currently running. Save it before closing?",
                parent=self.root,
            )
            if save:
                try:
                    self.storage.add_session(self.session_start, datetime.datetime.now())
                    self.storage.data["current_session_plan"] = ""
                    self.storage.save()
                except OSError as error:
                    messagebox.showerror("Could not save session", str(error), parent=self.root)
                    return
        self._stop_metronome()
        self._stop_tuner_tone()
        self.audio.cleanup()
        self.root.destroy()


def main():
    root = tk.Tk()
    try:
        PracticeTrackerApp(root)
    except (OSError, ValueError) as error:
        messagebox.showerror("Practice Tracker could not start", str(error), parent=root)
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
