$ErrorActionPreference = 'Stop'

Add-Type -AssemblyName PresentationFramework
Add-Type -AssemblyName PresentationCore
Add-Type -AssemblyName WindowsBase

$script:Books = @(
    @{ Name = 'Genesis'; Chapters = 50 }, @{ Name = 'Exodus'; Chapters = 40 }
    @{ Name = 'Leviticus'; Chapters = 27 }, @{ Name = 'Numbers'; Chapters = 36 }
    @{ Name = 'Deuteronomy'; Chapters = 34 }, @{ Name = 'Joshua'; Chapters = 24 }
    @{ Name = 'Judges'; Chapters = 21 }, @{ Name = 'Ruth'; Chapters = 4 }
    @{ Name = '1 Samuel'; Chapters = 31 }, @{ Name = '2 Samuel'; Chapters = 24 }
    @{ Name = '1 Kings'; Chapters = 22 }, @{ Name = '2 Kings'; Chapters = 25 }
    @{ Name = '1 Chronicles'; Chapters = 29 }, @{ Name = '2 Chronicles'; Chapters = 36 }
    @{ Name = 'Ezra'; Chapters = 10 }, @{ Name = 'Nehemiah'; Chapters = 13 }
    @{ Name = 'Esther'; Chapters = 10 }, @{ Name = 'Job'; Chapters = 42 }
    @{ Name = 'Psalms'; Chapters = 150 }, @{ Name = 'Proverbs'; Chapters = 31 }
    @{ Name = 'Ecclesiastes'; Chapters = 12 }, @{ Name = 'Song of Solomon'; Chapters = 8 }
    @{ Name = 'Isaiah'; Chapters = 66 }, @{ Name = 'Jeremiah'; Chapters = 52 }
    @{ Name = 'Lamentations'; Chapters = 5 }, @{ Name = 'Ezekiel'; Chapters = 48 }
    @{ Name = 'Daniel'; Chapters = 12 }, @{ Name = 'Hosea'; Chapters = 14 }
    @{ Name = 'Joel'; Chapters = 3 }, @{ Name = 'Amos'; Chapters = 9 }
    @{ Name = 'Obadiah'; Chapters = 1 }, @{ Name = 'Jonah'; Chapters = 4 }
    @{ Name = 'Micah'; Chapters = 7 }, @{ Name = 'Nahum'; Chapters = 3 }
    @{ Name = 'Habakkuk'; Chapters = 3 }, @{ Name = 'Zephaniah'; Chapters = 3 }
    @{ Name = 'Haggai'; Chapters = 2 }, @{ Name = 'Zechariah'; Chapters = 14 }
    @{ Name = 'Malachi'; Chapters = 4 }, @{ Name = 'Matthew'; Chapters = 28 }
    @{ Name = 'Mark'; Chapters = 16 }, @{ Name = 'Luke'; Chapters = 24 }
    @{ Name = 'John'; Chapters = 21 }, @{ Name = 'Acts'; Chapters = 28 }
    @{ Name = 'Romans'; Chapters = 16 }, @{ Name = '1 Corinthians'; Chapters = 16 }
    @{ Name = '2 Corinthians'; Chapters = 13 }, @{ Name = 'Galatians'; Chapters = 6 }
    @{ Name = 'Ephesians'; Chapters = 6 }, @{ Name = 'Philippians'; Chapters = 4 }
    @{ Name = 'Colossians'; Chapters = 4 }, @{ Name = '1 Thessalonians'; Chapters = 5 }
    @{ Name = '2 Thessalonians'; Chapters = 3 }, @{ Name = '1 Timothy'; Chapters = 6 }
    @{ Name = '2 Timothy'; Chapters = 4 }, @{ Name = 'Titus'; Chapters = 3 }
    @{ Name = 'Philemon'; Chapters = 1 }, @{ Name = 'Hebrews'; Chapters = 13 }
    @{ Name = 'James'; Chapters = 5 }, @{ Name = '1 Peter'; Chapters = 5 }
    @{ Name = '2 Peter'; Chapters = 3 }, @{ Name = '1 John'; Chapters = 5 }
    @{ Name = '2 John'; Chapters = 1 }, @{ Name = '3 John'; Chapters = 1 }
    @{ Name = 'Jude'; Chapters = 1 }, @{ Name = 'Revelation'; Chapters = 22 }
)

$script:Verses = @(
    @{ Reference = 'Psalm 118:24'; Text = 'This is the day which the LORD hath made; we will rejoice and be glad in it.' }
    @{ Reference = 'Psalm 23:1'; Text = 'The LORD is my shepherd; I shall not want.' }
    @{ Reference = 'Psalm 46:1'; Text = 'God is our refuge and strength, a very present help in trouble.' }
    @{ Reference = 'Psalm 56:3'; Text = 'What time I am afraid, I will trust in thee.' }
    @{ Reference = 'Psalm 119:105'; Text = 'Thy word is a lamp unto my feet, and a light unto my path.' }
    @{ Reference = 'Proverbs 3:5-6'; Text = 'Trust in the LORD with all thine heart; and lean not unto thine own understanding. In all thy ways acknowledge him, and he shall direct thy paths.' }
    @{ Reference = 'Isaiah 40:31'; Text = 'But they that wait upon the LORD shall renew their strength; they shall mount up with wings as eagles; they shall run, and not be weary; and they shall walk, and not faint.' }
    @{ Reference = 'Isaiah 41:10'; Text = 'Fear thou not; for I am with thee: be not dismayed; for I am thy God: I will strengthen thee; yea, I will help thee; yea, I will uphold thee with the right hand of my righteousness.' }
    @{ Reference = 'Matthew 5:16'; Text = 'Let your light so shine before men, that they may see your good works, and glorify your Father which is in heaven.' }
    @{ Reference = 'Matthew 6:34'; Text = 'Take therefore no thought for the morrow: for the morrow shall take thought for the things of itself. Sufficient unto the day is the evil thereof.' }
    @{ Reference = 'Matthew 11:28'; Text = 'Come unto me, all ye that labour and are heavy laden, and I will give you rest.' }
    @{ Reference = 'Matthew 19:26'; Text = 'But Jesus beheld them, and said unto them, With men this is impossible; but with God all things are possible.' }
    @{ Reference = 'John 8:12'; Text = 'I am the light of the world: he that followeth me shall not walk in darkness, but shall have the light of life.' }
    @{ Reference = 'John 14:27'; Text = 'Peace I leave with you, my peace I give unto you: not as the world giveth, give I unto you. Let not your heart be troubled, neither let it be afraid.' }
    @{ Reference = 'Romans 8:28'; Text = 'And we know that all things work together for good to them that love God, to them who are the called according to his purpose.' }
    @{ Reference = 'Romans 12:12'; Text = 'Rejoicing in hope; patient in tribulation; continuing instant in prayer;' }
    @{ Reference = '1 Corinthians 16:14'; Text = 'Let all your things be done with charity.' }
    @{ Reference = 'Philippians 4:6-7'; Text = 'Be careful for nothing; but in every thing by prayer and supplication with thanksgiving let your requests be made known unto God. And the peace of God, which passeth all understanding, shall keep your hearts and minds through Christ Jesus.' }
    @{ Reference = 'Philippians 4:13'; Text = 'I can do all things through Christ which strengtheneth me.' }
    @{ Reference = 'Colossians 3:23'; Text = 'And whatsoever ye do, do it heartily, as to the Lord, and not unto men;' }
    @{ Reference = '1 Thessalonians 5:16-18'; Text = 'Rejoice evermore. Pray without ceasing. In every thing give thanks: for this is the will of God in Christ Jesus concerning you.' }
    @{ Reference = '2 Timothy 1:7'; Text = 'For God hath not given us the spirit of fear; but of power, and of love, and of a sound mind.' }
    @{ Reference = 'Hebrews 11:1'; Text = 'Now faith is the substance of things hoped for, the evidence of things not seen.' }
    @{ Reference = 'James 1:5'; Text = 'If any of you lack wisdom, let him ask of God, that giveth to all men liberally, and upbraideth not; and it shall be given him.' }
    @{ Reference = 'James 1:17'; Text = 'Every good gift and every perfect gift is from above, and cometh down from the Father of lights, with whom is no variableness, neither shadow of turning.' }
    @{ Reference = '1 Peter 5:7'; Text = 'Casting all your care upon him; for he careth for you.' }
    @{ Reference = '1 John 4:19'; Text = 'We love him, because he first loved us.' }
    @{ Reference = 'Deuteronomy 31:6'; Text = 'Be strong and of a good courage, fear not, nor be afraid of them: for the LORD thy God, he it is that doth go with thee; he will not fail thee, nor forsake thee.' }
    @{ Reference = 'Joshua 1:9'; Text = 'Be strong and of a good courage; be not afraid, neither be thou dismayed: for the LORD thy God is with thee whithersoever thou goest.' }
    @{ Reference = 'Zephaniah 3:17'; Text = 'The LORD thy God in the midst of thee is mighty; he will save, he will rejoice over thee with joy; he will rest in his love, he will joy over thee with singing.' }
)

$script:DataDirectory = Join-Path $env:LOCALAPPDATA 'BrightPathBible'
$script:DataFile = Join-Path $script:DataDirectory 'reading-data.json'
$script:Data = @{ Version = 1; Readings = @{} }

if (Test-Path -LiteralPath $script:DataFile) {
    $savedData = Get-Content -LiteralPath $script:DataFile -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($savedData.Version -ne 1) {
        throw "The saved reading data uses an unsupported format version."
    }
    if ($savedData.Readings) {
        foreach ($property in $savedData.Readings.PSObject.Properties) {
            $script:Data.Readings[$property.Name] = @(
                foreach ($entry in $property.Value) {
                    @{
                        Book = [string]$entry.Book
                        Start = [int]$entry.Start
                        End = [int]$entry.End
                    }
                }
            )
        }
    }
}

function Save-ReadingData {
    if (-not (Test-Path -LiteralPath $script:DataDirectory)) {
        New-Item -ItemType Directory -Path $script:DataDirectory -Force | Out-Null
    }
    $json = ConvertTo-Json -InputObject $script:Data -Depth 8
    $temporaryFile = $script:DataFile + '.tmp'
    [System.IO.File]::WriteAllText($temporaryFile, $json, (New-Object System.Text.UTF8Encoding($false)))
    Move-Item -LiteralPath $temporaryFile -Destination $script:DataFile -Force
}

function Get-BookByName([string]$name) {
    foreach ($book in $script:Books) {
        if ($book.Name -eq $name) { return $book }
    }
    return $null
}

function Get-ReadChapters {
    $read = @{}
    foreach ($date in $script:Data.Readings.Keys) {
        foreach ($entry in $script:Data.Readings[$date]) {
            for ($chapter = [int]$entry.Start; $chapter -le [int]$entry.End; $chapter++) {
                $key = '{0}|{1}' -f $entry.Book, $chapter
                $read[$key] = $true
            }
        }
    }
    return $read
}

function Get-StreakStats {
    $dates = @(
        foreach ($date in $script:Data.Readings.Keys) {
            if (@($script:Data.Readings[$date]).Count -gt 0) {
                [datetime]::ParseExact($date, 'yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture).Date
            }
        }
    )
    $uniqueDates = @($dates | Sort-Object -Unique)
    if ($uniqueDates.Count -eq 0) { return @{ Current = 0; Longest = 0 } }

    $dateSet = @{}
    foreach ($date in $uniqueDates) { $dateSet[$date.ToString('yyyy-MM-dd')] = $true }
    $current = 0
    $cursor = [datetime]::Today
    if (-not $dateSet.ContainsKey($cursor.ToString('yyyy-MM-dd'))) { $cursor = $cursor.AddDays(-1) }
    while ($dateSet.ContainsKey($cursor.ToString('yyyy-MM-dd'))) {
        $current++
        $cursor = $cursor.AddDays(-1)
    }

    $longest = 0
    $run = 0
    $previous = $null
    foreach ($date in $uniqueDates) {
        if ($null -ne $previous -and $date -eq $previous.AddDays(1)) {
            $run++
        } else {
            $run = 1
        }
        if ($run -gt $longest) { $longest = $run }
        $previous = $date
    }
    return @{ Current = $current; Longest = $longest }
}

[xml]$xaml = @'
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="Bright Path Bible" Height="820" Width="1100"
        MinHeight="680" MinWidth="830" WindowStartupLocation="CenterScreen"
        Background="#F7F5F0" FontFamily="Segoe UI" Foreground="#282541">
  <Window.Resources>
    <Style x:Key="NavButton" TargetType="Button">
      <Setter Property="Background" Value="Transparent"/>
      <Setter Property="Foreground" Value="#625F76"/>
      <Setter Property="BorderThickness" Value="0"/>
      <Setter Property="Padding" Value="16,10"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="FontWeight" Value="SemiBold"/>
      <Setter Property="Cursor" Value="Hand"/>
      <Setter Property="Margin" Value="0,0,6,0"/>
    </Style>
    <Style x:Key="PrimaryButton" TargetType="Button">
      <Setter Property="Background" Value="#6557C8"/>
      <Setter Property="Foreground" Value="White"/>
      <Setter Property="BorderThickness" Value="0"/>
      <Setter Property="Padding" Value="20,12"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="FontWeight" Value="SemiBold"/>
      <Setter Property="Cursor" Value="Hand"/>
    </Style>
    <Style x:Key="Card" TargetType="Border">
      <Setter Property="Background" Value="White"/>
      <Setter Property="CornerRadius" Value="16"/>
      <Setter Property="Padding" Value="22"/>
      <Setter Property="Margin" Value="0,0,0,16"/>
    </Style>
    <Style TargetType="TextBox">
      <Setter Property="Padding" Value="10,8"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="BorderBrush" Value="#DEDCE8"/>
      <Setter Property="BorderThickness" Value="1"/>
      <Setter Property="Background" Value="White"/>
    </Style>
    <Style TargetType="ComboBox">
      <Setter Property="Padding" Value="8,6"/>
      <Setter Property="FontSize" Value="14"/>
      <Setter Property="BorderBrush" Value="#DEDCE8"/>
    </Style>
    <Style TargetType="DatePicker">
      <Setter Property="Padding" Value="4"/>
      <Setter Property="FontSize" Value="14"/>
    </Style>
  </Window.Resources>
  <Grid Margin="28,20,28,12">
    <Grid.RowDefinitions>
      <RowDefinition Height="Auto"/>
      <RowDefinition Height="Auto"/>
      <RowDefinition Height="*"/>
      <RowDefinition Height="Auto"/>
    </Grid.RowDefinitions>
    <Grid Grid.Row="0" Margin="0,0,0,18">
      <Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="Auto"/></Grid.ColumnDefinitions>
      <StackPanel Orientation="Horizontal" VerticalAlignment="Center">
        <Border Width="38" Height="38" CornerRadius="12" Background="#EEEAFE" Margin="0,0,12,0">
          <TextBlock Text="B" Foreground="#6557C8" FontSize="21" FontWeight="Bold" HorizontalAlignment="Center" VerticalAlignment="Center"/>
        </Border>
        <StackPanel VerticalAlignment="Center">
          <TextBlock Text="Bright Path" FontSize="20" FontWeight="Bold"/>
          <TextBlock Text="A little time in the Word, every day." FontSize="12" Foreground="#77748A"/>
        </StackPanel>
      </StackPanel>
      <TextBlock x:Name="HeaderDate" Grid.Column="1" VerticalAlignment="Center" Foreground="#77748A" FontSize="13"/>
    </Grid>
    <Border Grid.Row="1" Background="#ECEAF3" CornerRadius="13" Padding="5" Margin="0,0,0,16">
      <StackPanel Orientation="Horizontal">
        <Button x:Name="TodayTab" Content="Today" Style="{StaticResource NavButton}" Background="White" Foreground="#5145AE"/>
        <Button x:Name="ProgressTab" Content="Bible progress" Style="{StaticResource NavButton}"/>
        <Button x:Name="HistoryTab" Content="Reading history" Style="{StaticResource NavButton}"/>
      </StackPanel>
    </Border>
    <Grid Grid.Row="2">
      <ScrollViewer x:Name="TodayPage" VerticalScrollBarVisibility="Auto">
        <StackPanel>
          <TextBlock x:Name="Greeting" FontSize="27" FontWeight="Bold" Margin="2,2,0,4"/>
          <TextBlock Text="A fresh day, a fresh page. You're doing great just by showing up." FontSize="14" Foreground="#77748A" Margin="2,0,0,18"/>
          <Border Background="#6557C8" CornerRadius="18" Padding="25" Margin="0,0,0,16">
            <StackPanel>
              <TextBlock Text="TODAY'S LITTLE LIGHT" Foreground="#E1DEFF" FontSize="11" FontWeight="Bold"/>
              <TextBlock x:Name="VerseText" TextWrapping="Wrap" Foreground="White" FontSize="21" FontWeight="SemiBold" Margin="0,14,0,12"/>
              <TextBlock x:Name="VerseReference" Foreground="#E1DEFF" FontSize="13" FontWeight="SemiBold"/>
              <TextBlock Text="King James Version (KJV) - Public domain" Foreground="#D1CDF2" FontSize="11" Margin="0,8,0,0"/>
            </StackPanel>
          </Border>
          <UniformGrid Columns="3" Margin="0,0,0,16">
            <Border Background="White" CornerRadius="14" Padding="18" Margin="0,0,10,0">
              <StackPanel><TextBlock Text="CURRENT STREAK" FontSize="10" FontWeight="Bold" Foreground="#77748A"/><TextBlock x:Name="CurrentStreak" FontSize="27" FontWeight="Bold" Margin="0,7,0,0"/><TextBlock x:Name="CurrentStreakUnit" Text="days in a row" FontSize="12" Foreground="#77748A"/></StackPanel>
            </Border>
            <Border Background="White" CornerRadius="14" Padding="18" Margin="0,0,10,0">
              <StackPanel><TextBlock Text="CHAPTERS READ" FontSize="10" FontWeight="Bold" Foreground="#77748A"/><TextBlock x:Name="ChaptersRead" FontSize="27" FontWeight="Bold" Margin="0,7,0,0"/><TextBlock Text="out of 1,189 chapters" FontSize="12" Foreground="#77748A"/></StackPanel>
            </Border>
            <Border Background="White" CornerRadius="14" Padding="18">
              <StackPanel><TextBlock Text="LONGEST STREAK" FontSize="10" FontWeight="Bold" Foreground="#77748A"/><TextBlock x:Name="LongestStreak" FontSize="27" FontWeight="Bold" Margin="0,7,0,0"/><TextBlock x:Name="LongestStreakUnit" Text="days - look at you go!" FontSize="12" Foreground="#77748A"/></StackPanel>
            </Border>
          </UniformGrid>
          <Border Style="{StaticResource Card}">
            <StackPanel>
              <TextBlock Text="Log a reading" FontSize="19" FontWeight="Bold"/>
              <TextBlock Text="Finished a chapter? Give it a little check-in." FontSize="13" Foreground="#77748A" Margin="0,4,0,16"/>
              <Grid>
                <Grid.ColumnDefinitions><ColumnDefinition Width="1.25*"/><ColumnDefinition Width="1.7*"/><ColumnDefinition Width="0.8*"/><ColumnDefinition Width="0.8*"/></Grid.ColumnDefinitions>
                <StackPanel Grid.Column="0" Margin="0,0,10,0"><TextBlock Text="READ ON" FontSize="10" FontWeight="Bold" Foreground="#77748A" Margin="0,0,0,6"/><DatePicker x:Name="ReadingDate"/></StackPanel>
                <StackPanel Grid.Column="1" Margin="0,0,10,0"><TextBlock Text="BOOK" FontSize="10" FontWeight="Bold" Foreground="#77748A" Margin="0,0,0,6"/><ComboBox x:Name="BookPicker" IsEditable="True" IsTextSearchEnabled="True" ToolTip="Choose or type a Bible book"/></StackPanel>
                <StackPanel Grid.Column="2" Margin="0,0,10,0"><TextBlock Text="FROM CH." FontSize="10" FontWeight="Bold" Foreground="#77748A" Margin="0,0,0,6"/><TextBox x:Name="StartChapter" Text="1" ToolTip="First chapter read"/></StackPanel>
                <StackPanel Grid.Column="3"><TextBlock Text="TO CH." FontSize="10" FontWeight="Bold" Foreground="#77748A" Margin="0,0,0,6"/><TextBox x:Name="EndChapter" Text="1" ToolTip="Last chapter read"/></StackPanel>
              </Grid>
              <Button x:Name="SaveReading" Content="Save this reading" Style="{StaticResource PrimaryButton}" HorizontalAlignment="Left" Margin="0,16,0,0"/>
            </StackPanel>
          </Border>
        </StackPanel>
      </ScrollViewer>
      <ScrollViewer x:Name="ProgressPage" VerticalScrollBarVisibility="Auto" Visibility="Collapsed">
        <StackPanel>
          <TextBlock Text="Your Bible journey" FontSize="27" FontWeight="Bold" Margin="2,2,0,4"/>
          <TextBlock Text="Every chapter counts. Pick up wherever you left off." FontSize="14" Foreground="#77748A" Margin="2,0,0,18"/>
          <Border Style="{StaticResource Card}">
            <StackPanel>
              <Grid Margin="0,0,0,10"><TextBlock Text="Your reading journey" FontSize="16" FontWeight="SemiBold"/><TextBlock x:Name="OverallProgressLabel" HorizontalAlignment="Right" FontSize="14" Foreground="#625F76"/></Grid>
              <ProgressBar x:Name="OverallProgressBar" Height="10" Minimum="0" Maximum="100" Foreground="#7669D5" Background="#EEEAF7" BorderThickness="0"/>
              <TextBlock Text="Progress is based on unique chapters you've logged, so rereading is always welcome." FontSize="12" Foreground="#77748A" Margin="0,9,0,0" TextWrapping="Wrap"/>
            </StackPanel>
          </Border>
          <TextBlock Text="OLD TESTAMENT" FontSize="11" FontWeight="Bold" Foreground="#77748A" Margin="2,0,0,10"/>
          <StackPanel x:Name="OldTestamentList"/>
          <TextBlock Text="NEW TESTAMENT" FontSize="11" FontWeight="Bold" Foreground="#77748A" Margin="2,8,0,10"/>
          <StackPanel x:Name="NewTestamentList"/>
        </StackPanel>
      </ScrollViewer>
      <ScrollViewer x:Name="HistoryPage" VerticalScrollBarVisibility="Auto" Visibility="Collapsed">
        <StackPanel>
          <TextBlock Text="Little by little" FontSize="27" FontWeight="Bold" Margin="2,2,0,4"/>
          <TextBlock Text="All the chapters you've taken time for, newest first." FontSize="14" Foreground="#77748A" Margin="2,0,0,18"/>
          <StackPanel x:Name="HistoryList"/>
        </StackPanel>
      </ScrollViewer>
    </Grid>
    <TextBlock x:Name="StatusText" Grid.Row="3" Text="Your reading history is saved on this computer." Foreground="#89869A" FontSize="11" Margin="2,10,0,0"/>
  </Grid>
</Window>
'@

$reader = New-Object System.Xml.XmlNodeReader $xaml
$script:Window = [Windows.Markup.XamlReader]::Load($reader)
foreach ($name in @(
    'HeaderDate', 'Greeting', 'VerseText', 'VerseReference', 'CurrentStreak',
    'ChaptersRead', 'LongestStreak', 'CurrentStreakUnit', 'LongestStreakUnit',
    'ReadingDate', 'BookPicker', 'StartChapter',
    'EndChapter', 'SaveReading', 'TodayTab', 'ProgressTab', 'HistoryTab',
    'TodayPage', 'ProgressPage', 'HistoryPage', 'OverallProgressLabel',
    'OverallProgressBar', 'OldTestamentList', 'NewTestamentList', 'HistoryList', 'StatusText'
)) {
    Set-Variable -Scope Script -Name $name -Value $script:Window.FindName($name)
}

foreach ($book in $script:Books) { [void]$script:BookPicker.Items.Add($book.Name) }
$script:BookPicker.SelectedIndex = 0
$script:ReadingDate.SelectedDate = [datetime]::Today
$script:HeaderDate.Text = [datetime]::Today.ToString('dddd, MMMM d')
$hour = (Get-Date).Hour
if ($hour -lt 12) { $greetingText = 'Good morning, reader.' }
elseif ($hour -lt 18) { $greetingText = 'Good afternoon, reader.' }
else { $greetingText = 'Good evening, reader.' }
$script:Greeting.Text = $greetingText
$seed = [int]([datetime]::Today.ToString('yyyyMMdd'))
$random = New-Object System.Random($seed)
$verse = $script:Verses[$random.Next(0, $script:Verses.Count)]
$script:VerseText.Text = '"' + $verse.Text + '"'
$script:VerseReference.Text = $verse.Reference

function Refresh-Progress {
    $read = Get-ReadChapters
    $totalRead = $read.Count
    $totalChapters = 0
    foreach ($book in $script:Books) { $totalChapters += $book.Chapters }
    $script:OverallProgressLabel.Text = '{0:N0} of {1:N0} chapters - {2:N1}%' -f $totalRead, $totalChapters, (100 * $totalRead / $totalChapters)
    $script:OverallProgressBar.Value = 100 * $totalRead / $totalChapters
    $script:OldTestamentList.Children.Clear()
    $script:NewTestamentList.Children.Clear()
    for ($index = 0; $index -lt $script:Books.Count; $index++) {
        $book = $script:Books[$index]
        $count = 0
        for ($chapter = 1; $chapter -le $book.Chapters; $chapter++) {
            if ($read.ContainsKey(('{0}|{1}' -f $book.Name, $chapter))) { $count++ }
        }
        $bookPanel = New-Object System.Windows.Controls.StackPanel
        $bookPanel.Margin = New-Object System.Windows.Thickness(0, 0, 0, 12)
        $row = New-Object System.Windows.Controls.Grid
        $column1 = New-Object System.Windows.Controls.ColumnDefinition
        $column1.Width = New-Object System.Windows.GridLength(1, [System.Windows.GridUnitType]::Star)
        $column2 = New-Object System.Windows.Controls.ColumnDefinition
        $column2.Width = [System.Windows.GridLength]::Auto
        [void]$row.ColumnDefinitions.Add($column1)
        [void]$row.ColumnDefinitions.Add($column2)
        $nameText = New-Object System.Windows.Controls.TextBlock
        $nameText.Text = $book.Name
        $nameText.FontSize = 13
        $nameText.FontWeight = [System.Windows.FontWeights]::SemiBold
        $nameText.VerticalAlignment = [System.Windows.VerticalAlignment]::Center
        [void]$row.Children.Add($nameText)
        $countText = New-Object System.Windows.Controls.TextBlock
        $countText.Text = '{0} / {1}' -f $count, $book.Chapters
        $countText.FontSize = 12
        $countText.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#77748A')
        $countText.VerticalAlignment = [System.Windows.VerticalAlignment]::Center
        [System.Windows.Controls.Grid]::SetColumn($countText, 1)
        [void]$row.Children.Add($countText)
        [void]$bookPanel.Children.Add($row)
        $bar = New-Object System.Windows.Controls.ProgressBar
        $bar.Minimum = 0
        $bar.Maximum = $book.Chapters
        $bar.Value = $count
        $bar.Height = 5
        $bar.Margin = New-Object System.Windows.Thickness(0, 6, 0, 0)
        $bar.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#7669D5')
        $bar.Background = [Windows.Media.BrushConverter]::new().ConvertFromString('#EEEAF7')
        [void]$bookPanel.Children.Add($bar)
        if ($index -lt 39) { [void]$script:OldTestamentList.Children.Add($bookPanel) }
        else { [void]$script:NewTestamentList.Children.Add($bookPanel) }
    }
}

function Refresh-History {
    $script:HistoryList.Children.Clear()
    $items = @(
        foreach ($date in $script:Data.Readings.Keys) {
            foreach ($entry in $script:Data.Readings[$date]) {
                @{ Date = $date; Entry = $entry }
            }
        }
    ) | Sort-Object { $_.Date } -Descending
    if ($items.Count -eq 0) {
        $empty = New-Object System.Windows.Controls.Border
        $empty.Background = [Windows.Media.BrushConverter]::new().ConvertFromString('#FFFFFF')
        $empty.CornerRadius = New-Object System.Windows.CornerRadius(16)
        $empty.Padding = New-Object System.Windows.Thickness(22)
        $message = New-Object System.Windows.Controls.TextBlock
        $message.Text = "No readings logged yet. Start with a chapter you love - there are no wrong places to begin!"
        $message.TextWrapping = [Windows.TextWrapping]::Wrap
        $message.FontSize = 14
        $message.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#77748A')
        $empty.Child = $message
        [void]$script:HistoryList.Children.Add($empty)
        return
    }
    foreach ($item in $items) {
        $entry = $item.Entry
        $border = New-Object System.Windows.Controls.Border
        $border.Style = $script:Window.Resources['Card']
        $border.Padding = New-Object System.Windows.Thickness(18, 14, 18, 14)
        $border.Margin = New-Object System.Windows.Thickness(0, 0, 0, 10)
        $row = New-Object System.Windows.Controls.Grid
        $colDate = New-Object System.Windows.Controls.ColumnDefinition
        $colDate.Width = New-Object System.Windows.GridLength(1.3, [System.Windows.GridUnitType]::Star)
        $colPassage = New-Object System.Windows.Controls.ColumnDefinition
        $colPassage.Width = New-Object System.Windows.GridLength(2, [System.Windows.GridUnitType]::Star)
        [void]$row.ColumnDefinitions.Add($colDate)
        [void]$row.ColumnDefinitions.Add($colPassage)
        $dateText = New-Object System.Windows.Controls.TextBlock
        $dateText.Text = [datetime]::ParseExact($item.Date, 'yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture).ToString('ddd, MMM d, yyyy')
        $dateText.FontSize = 13
        $dateText.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#77748A')
        $dateText.VerticalAlignment = [Windows.VerticalAlignment]::Center
        [void]$row.Children.Add($dateText)
        $passage = New-Object System.Windows.Controls.TextBlock
        if ([int]$entry.Start -eq [int]$entry.End) {
            $passage.Text = '{0} {1}' -f $entry.Book, $entry.Start
        } else {
            $passage.Text = '{0} {1}-{2}' -f $entry.Book, $entry.Start, $entry.End
        }
        $passage.FontSize = 14
        $passage.FontWeight = [System.Windows.FontWeights]::SemiBold
        $passage.VerticalAlignment = [Windows.VerticalAlignment]::Center
        [System.Windows.Controls.Grid]::SetColumn($passage, 1)
        [void]$row.Children.Add($passage)
        $border.Child = $row
        [void]$script:HistoryList.Children.Add($border)
    }
}

function Refresh-Dashboard {
    $read = Get-ReadChapters
    $streak = Get-StreakStats
    $script:CurrentStreak.Text = [string]$streak.Current
    $script:LongestStreak.Text = [string]$streak.Longest
    $script:CurrentStreakUnit.Text = if ($streak.Current -eq 1) { 'day in a row' } else { 'days in a row' }
    $script:LongestStreakUnit.Text = if ($streak.Longest -eq 1) { 'day - look at you go!' } else { 'days - look at you go!' }
    $script:ChaptersRead.Text = [string]$read.Count
}

function Show-Page([string]$page) {
    $script:TodayPage.Visibility = [Windows.Visibility]::Collapsed
    $script:ProgressPage.Visibility = [Windows.Visibility]::Collapsed
    $script:HistoryPage.Visibility = [Windows.Visibility]::Collapsed
    foreach ($button in @($script:TodayTab, $script:ProgressTab, $script:HistoryTab)) {
        $button.ClearValue([Windows.Controls.Control]::BackgroundProperty)
        $button.ClearValue([Windows.Controls.Control]::ForegroundProperty)
    }
    if ($page -eq 'progress') {
        $script:ProgressPage.Visibility = [Windows.Visibility]::Visible
        $script:ProgressTab.Background = [Windows.Media.BrushConverter]::new().ConvertFromString('#FFFFFF')
        $script:ProgressTab.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#5145AE')
    } elseif ($page -eq 'history') {
        $script:HistoryPage.Visibility = [Windows.Visibility]::Visible
        $script:HistoryTab.Background = [Windows.Media.BrushConverter]::new().ConvertFromString('#FFFFFF')
        $script:HistoryTab.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#5145AE')
    } else {
        $script:TodayPage.Visibility = [Windows.Visibility]::Visible
        $script:TodayTab.Background = [Windows.Media.BrushConverter]::new().ConvertFromString('#FFFFFF')
        $script:TodayTab.Foreground = [Windows.Media.BrushConverter]::new().ConvertFromString('#5145AE')
    }
}

$script:TodayTab.Add_Click({ Show-Page 'today' })
$script:ProgressTab.Add_Click({ Show-Page 'progress' })
$script:HistoryTab.Add_Click({ Show-Page 'history' })
$script:SaveReading.Add_Click({
    $bookName = [string]$script:BookPicker.Text
    $book = Get-BookByName $bookName
    $start = 0
    $end = 0
    $validStart = [int]::TryParse($script:StartChapter.Text, [ref]$start)
    $validEnd = [int]::TryParse($script:EndChapter.Text, [ref]$end)
    $selectedDate = $script:ReadingDate.SelectedDate
    if ($null -eq $book) {
        [System.Windows.MessageBox]::Show($script:Window, 'Choose a Bible book from the list first.', 'A tiny check-in', 'OK', 'Information') | Out-Null
        return
    }
    if (-not $validStart -or -not $validEnd -or $start -lt 1 -or $end -lt $start -or $end -gt $book.Chapters) {
        [System.Windows.MessageBox]::Show($script:Window, ('Enter a chapter range from 1 to {0} for {1}.' -f $book.Chapters, $book.Name), 'Check those chapters', 'OK', 'Information') | Out-Null
        return
    }
    if ($null -eq $selectedDate) {
        [System.Windows.MessageBox]::Show($script:Window, 'Choose the day you did your reading.', 'Choose a date', 'OK', 'Information') | Out-Null
        return
    }
    $dateKey = $selectedDate.ToString('yyyy-MM-dd')
    $newEntry = @{ Book = $book.Name; Start = $start; End = $end }
    $existing = @()
    if ($script:Data.Readings.ContainsKey($dateKey)) { $existing = @($script:Data.Readings[$dateKey]) }
    $script:Data.Readings[$dateKey] = @($existing) + @($newEntry)
    try {
        Save-ReadingData
        Refresh-Dashboard
        Refresh-Progress
        Refresh-History
        $script:StatusText.Text = 'Saved on this computer - ' + $book.Name + ' ' + $start + $(if ($end -gt $start) { '-' + $end } else { '' }) + ' added.'
        $script:StartChapter.Text = [string]($end + 1)
        $script:EndChapter.Text = [string]($end + 1)
    } catch {
        $script:StatusText.Text = 'Could not save your reading. Your entry is still shown until you close the app.'
        [System.Windows.MessageBox]::Show($script:Window, ('Your reading was added for this session, but could not be saved to disk.' + [Environment]::NewLine + $_.Exception.Message), 'Could not save reading', 'OK', 'Error') | Out-Null
    }
})

Refresh-Dashboard
Refresh-Progress
Refresh-History
[void]$script:Window.ShowDialog()
