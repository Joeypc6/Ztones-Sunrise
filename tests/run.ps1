# Ztones' test game, offscreen and muted (session rules), for the Terminal panel. The tests are driven separately
# (tests/ingame.sh through the control socket Z:\Sunrise\launcher\game-control-ztonestest.json).
#   powershell -NoProfile -ExecutionPolicy Bypass -File "Z:\AE2 Converter\ztones-fork\tests\run.ps1" -World W [-Build] [-NoZtones]
# -Build installs ztones.smod and GuideME (main-mods) into profile ztonestest and native-builds them.
# -NoZtones turns Ztones off in sunrise-mods.txt (the performance baseline in the same world).
param([string] $World = 'ZtonesTest', [switch] $Build, [switch] $NoZtones)
$B = 'Z:\AE2Converter-build'
if (Test-Path "$B\PAUSED-USER-PLAYING.txt") { throw 'paused: the user is playing' }
if ($Build) {
  $mods = @('Z:\AE2 Converter\ztones-fork\target\sunrise-mod\ztones.smod', "$B\main-mods\guideme.smod")
  & "$B\play-main6527.ps1" -Profile ztonestest -Mods $mods
}
$list = 'Z:\Sunrise\game\instances\ztonestest\sunrise-mods.txt'
$on = if ($NoZtones) { 'false' } else { 'true' }
if (Test-Path $list) { (Get-Content $list) -replace '^mod\.ztones:.*', "mod.ztones:$on" | Set-Content $list -Encoding ascii }
& "$B\mute-profile.ps1" -Profile ztonestest
$env:SUNRISE_PROFILE = "$B\tmp\ztones-perf"
& "$B\run-main6527.ps1" -Profile ztonestest -World $World
