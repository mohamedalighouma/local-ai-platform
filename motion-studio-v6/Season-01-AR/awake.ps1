$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -Namespace SeasonAR -Name Activity -MemberDefinition '[System.Runtime.InteropServices.DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint flags);'
$proc=Get-Process -Id $RenderPID
if ($proc.Name -ne 'node') { throw 'No render worker' }
while (!$proc.HasExited -and (Test-Path 'arabic.lock')){
  $st=Get-Content -Raw -Encoding UTF8 queue.json|ConvertFrom-Json
  if ($st.pid -ne $proc.Id -or $st.stage -in @('complete','halted')) {break}
  if (($st.stage -notin @('awaiting','waiting')) -and ([System.Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus -eq 'Online') -and (([datetime]::UtcNow-[datetime]::Parse($st.when).ToUniversalTime()).TotalMinutes -lt 180)){
      $null=[SeasonAR.Activity]::SetThreadExecutionState(1)
  }
  if($proc.WaitForExit(48000)){break}
}
