# The performance baseline: profile ztonesbase with GuideME only (no Ztones), playing a copy of a ztonestest world.
#   powershell -NoProfile -ExecutionPolicy Bypass -File "Z:\AE2 Converter\ztones-fork\tests\baseline.ps1" -World ZtonesTest4 [-Build]
param([string] $World = 'ZtonesTest4', [switch] $Build)
$B = 'Z:\AE2Converter-build'
if (Test-Path "$B\PAUSED-USER-PLAYING.txt") { throw 'paused: the user is playing' }
if ($Build) { & "$B\play-main6527.ps1" -Profile ztonesbase -Mods @("$B\main-mods\guideme.smod") }
$from = "Z:\Sunrise\game\instances\ztonestest\saves\$World"
$to = "Z:\Sunrise\game\instances\ztonesbase\saves\$World-base"
if (-not (Test-Path $to)) { Copy-Item $from $to -Recurse }
& "$B\mute-profile.ps1" -Profile ztonesbase
$env:SUNRISE_PROFILE = "$B\tmp\ztones-perf-base"
& "$B\run-main6527.ps1" -Profile ztonesbase -World "$World-base"
