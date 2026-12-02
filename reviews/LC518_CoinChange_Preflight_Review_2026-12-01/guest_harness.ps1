$ErrorActionPreference = 'Stop'
shutdown.exe /s /t 150 /f | Out-Null

$jobSource = @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
public static class CoinChangeJob
{
    [StructLayout(LayoutKind.Sequential)] public struct Basic
    {
        public long PerProcessUserTimeLimit;
        public long PerJobUserTimeLimit;
        public uint LimitFlags;
        public UIntPtr MinimumWorkingSetSize;
        public UIntPtr MaximumWorkingSetSize;
        public uint ActiveProcessLimit;
        public UIntPtr Affinity;
        public uint PriorityClass;
        public uint SchedulingClass;
    }
    [StructLayout(LayoutKind.Sequential)] public struct Io
    {
        public ulong ReadOperationCount, WriteOperationCount, OtherOperationCount;
        public ulong ReadTransferCount, WriteTransferCount, OtherTransferCount;
    }
    [StructLayout(LayoutKind.Sequential)] public struct Extended
    {
        public Basic BasicLimitInformation;
        public Io IoInfo;
        public UIntPtr ProcessMemoryLimit, JobMemoryLimit, PeakProcessMemoryUsed, PeakJobMemoryUsed;
    }
    [StructLayout(LayoutKind.Sequential)] public struct AssociatePort
    {
        public IntPtr CompletionKey;
        public IntPtr CompletionPort;
    }
    public sealed class CreatedJob
    {
        public IntPtr Job;
        public IntPtr Port;
    }
    public sealed class JobQuery
    {
        public ulong MemoryLimitBytes;
        public ulong PeakJobMemoryBytes;
        public uint LimitFlags;
        public bool JobMemoryLimitMessageReceived;
        public long LimitEventProcessId;
        public uint[] CompletionMessages;
    }
    [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)]
    static extern IntPtr CreateJobObject(IntPtr attributes, string name);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool SetInformationJobObject(IntPtr job, int infoClass, IntPtr info, uint length);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool QueryInformationJobObject(IntPtr job, int infoClass, IntPtr info, uint length, out uint returned);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern IntPtr OpenProcess(uint access, bool inherit, uint processId);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool TerminateJobObject(IntPtr job, uint exitCode);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool CloseHandle(IntPtr handle);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern IntPtr CreateIoCompletionPort(IntPtr file, IntPtr existingPort, IntPtr completionKey, uint threads);
    [DllImport("kernel32.dll", SetLastError=true)]
    static extern bool GetQueuedCompletionStatus(IntPtr port, out uint bytes, out IntPtr completionKey,
                                                 out IntPtr overlapped, uint milliseconds);

    public static CreatedJob Create(ulong memoryBytes, long cpuTimeTicks)
    {
        IntPtr job = CreateJobObject(IntPtr.Zero, null);
        if (job == IntPtr.Zero) throw new Win32Exception(Marshal.GetLastWin32Error());
        IntPtr port = CreateIoCompletionPort(new IntPtr(-1), IntPtr.Zero, IntPtr.Zero, 1);
        if (port == IntPtr.Zero)
        {
            int error = Marshal.GetLastWin32Error();
            CloseHandle(job);
            throw new Win32Exception(error);
        }
        var limits = new Extended();
        limits.BasicLimitInformation.LimitFlags = 0x200 | 0x2000;
        limits.JobMemoryLimit = new UIntPtr(memoryBytes);
        if (cpuTimeTicks > 0)
        {
            limits.BasicLimitInformation.LimitFlags |= 0x4;
            limits.BasicLimitInformation.PerJobUserTimeLimit = cpuTimeTicks;
        }
        IntPtr buffer = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(Extended)));
        try
        {
            Marshal.StructureToPtr(limits, buffer, false);
            if (!SetInformationJobObject(job, 9, buffer, (uint)Marshal.SizeOf(typeof(Extended))))
                throw new Win32Exception(Marshal.GetLastWin32Error());
        }
        finally { Marshal.FreeHGlobal(buffer); }
        var association = new AssociatePort { CompletionKey = IntPtr.Zero, CompletionPort = port };
        IntPtr associationBuffer = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(AssociatePort)));
        try
        {
            Marshal.StructureToPtr(association, associationBuffer, false);
            // Associate while the job is inactive so process/limit notifications
            // cannot be missed before the worker is assigned.
            if (!SetInformationJobObject(job, 7, associationBuffer, (uint)Marshal.SizeOf(typeof(AssociatePort))))
                throw new Win32Exception(Marshal.GetLastWin32Error());
        }
        finally { Marshal.FreeHGlobal(associationBuffer); }
        return new CreatedJob { Job = job, Port = port };
    }
    public static void Assign(IntPtr job, int processId)
    {
        IntPtr process = OpenProcess(0x100 | 0x1, false, (uint)processId);
        if (process == IntPtr.Zero) throw new Win32Exception(Marshal.GetLastWin32Error());
        try
        {
            if (!AssignProcessToJobObject(job, process))
                throw new Win32Exception(Marshal.GetLastWin32Error());
        }
        finally { CloseHandle(process); }
    }
    public static void Kill(IntPtr job)
    {
        if (!TerminateJobObject(job, 124)) throw new Win32Exception(Marshal.GetLastWin32Error());
    }
    public static JobQuery Query(IntPtr job, IntPtr port, int waitForLimitMessageMs)
    {
        IntPtr buffer = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(Extended)));
        Extended value;
        try
        {
            uint returned;
            if (!QueryInformationJobObject(job, 9, buffer, (uint)Marshal.SizeOf(typeof(Extended)), out returned))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            value = (Extended)Marshal.PtrToStructure(buffer, typeof(Extended));
        }
        finally { Marshal.FreeHGlobal(buffer); }
        var messages = new System.Collections.Generic.List<uint>();
        bool memoryLimitMessage = false;
        long processId = 0;
        var deadline = Environment.TickCount64 + waitForLimitMessageMs;
        while (Environment.TickCount64 < deadline && !memoryLimitMessage)
        {
            uint message;
            IntPtr key, overlapped;
            uint remaining = (uint)Math.Max(1, deadline - Environment.TickCount64);
            bool received = GetQueuedCompletionStatus(port, out message, out key, out overlapped, remaining);
            if (!received)
            {
                int error = Marshal.GetLastWin32Error();
                if (error == 258) break; // WAIT_TIMEOUT
                throw new Win32Exception(error);
            }
            messages.Add(message);
            if (message == 10) // JOB_OBJECT_MSG_JOB_MEMORY_LIMIT
            {
                memoryLimitMessage = true;
                processId = overlapped.ToInt64();
            }
        }
        return new JobQuery {
            MemoryLimitBytes = value.JobMemoryLimit.ToUInt64(),
            PeakJobMemoryBytes = value.PeakJobMemoryUsed.ToUInt64(),
            LimitFlags = value.BasicLimitInformation.LimitFlags,
            JobMemoryLimitMessageReceived = memoryLimitMessage,
            LimitEventProcessId = processId,
            CompletionMessages = messages.ToArray()
        };
    }
    public static void Close(IntPtr job, IntPtr port)
    {
        if (job != IntPtr.Zero) CloseHandle(job);
        if (port != IntPtr.Zero) CloseHandle(port);
    }
}
public static class CoinChangeDrain
{
    public sealed class Result { public byte[] Bytes; public bool Overflow; }
    public static System.Threading.Tasks.Task<Result> ReadAsync(System.IO.Stream input, int cap)
    {
        return System.Threading.Tasks.Task.Factory.StartNew(() => {
            var result = new Result();
            using (var buffer = new System.IO.MemoryStream())
            {
                var chunk = new byte[4096]; int count; long total = 0;
                while ((count = input.Read(chunk, 0, chunk.Length)) > 0)
                {
                    total += count;
                    int keep = (int)Math.Max(0, Math.Min(count, cap + 1 - buffer.Length));
                    if (keep > 0) buffer.Write(chunk, 0, keep);
                    if (total > cap) result.Overflow = true;
                }
                result.Bytes = buffer.ToArray();
            }
            return result;
        }, System.Threading.CancellationToken.None,
           System.Threading.Tasks.TaskCreationOptions.LongRunning,
           System.Threading.Tasks.TaskScheduler.Default);
    }
}
'@
Add-Type -TypeDefinition $jobSource -Language CSharp

function Invoke-Worker([string]$Mode, [string]$FirstLine, [string]$SecondLine,
                       [int]$TimeoutMs, [long]$CpuTicks = 0) {
    $start = [Diagnostics.ProcessStartInfo]::new()
    $start.FileName = 'C:\fc-python\python.exe'
    $start.Arguments = '-S C:\fc-runner\guest_worker.py ' + $Mode
    $start.WorkingDirectory = 'C:\fc-runner'
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $start.RedirectStandardInput = $true
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    $start.EnvironmentVariables['PYTHONHOME'] = 'C:\fc-python'
    $start.EnvironmentVariables['PYTHONPATH'] = ''
    $start.EnvironmentVariables['PYTHONNOUSERSITE'] = '1'
    $start.EnvironmentVariables['PYTHONUTF8'] = '1'

    $process = [Diagnostics.Process]::new()
    $process.StartInfo = $start
    $job = [IntPtr]::Zero
    $port = [IntPtr]::Zero
    $timer = [Diagnostics.Stopwatch]::StartNew()
    try {
        # Configure the job before the worker exists. The worker is trusted and
        # receives any operation request only after assignment succeeds.
        $created = [CoinChangeJob]::Create(128MB, $CpuTicks)
        $job = $created.Job
        $port = $created.Port
        if (-not $process.Start()) { throw 'Worker process did not start.' }
        [CoinChangeJob]::Assign($job, $process.Id)
        $stdoutTask = [CoinChangeDrain]::ReadAsync($process.StandardOutput.BaseStream, 16384)
        $stderrTask = [CoinChangeDrain]::ReadAsync($process.StandardError.BaseStream, 16384)
        $jobAssignedBeforeRequest = $true
        if ($FirstLine) { $process.StandardInput.WriteLine($FirstLine) }
        if ($SecondLine) { $process.StandardInput.WriteLine($SecondLine) }
        $process.StandardInput.Close()
        $exitedInTime = $process.WaitForExit($TimeoutMs)
        $timedOut = -not $exitedInTime
        if ($timedOut) {
            [CoinChangeJob]::Kill($job)
            $process.WaitForExit(5000) | Out-Null
        }
        if (-not $stdoutTask.Wait(5000) -or -not $stderrTask.Wait(5000)) {
            [CoinChangeJob]::Kill($job)
            throw 'Worker output drain exceeded its hard wait.'
        }
        $memory = [CoinChangeJob]::Query($job, $port, 2000)
        $exitCode = if ($process.HasExited) { $process.ExitCode } else { $null }
        $exitState = if ($timedOut) {
            'TERMINATED_BY_WALL_TIMEOUT'
        } elseif ($null -eq $exitCode) {
            'STILL_RUNNING'
        } elseif ($exitCode -eq 0) {
            'EXITED_NORMALLY'
        } else {
            'EXITED_NONZERO'
        }
        return [ordered]@{
            mode = $Mode
            worker_process_id = $process.Id
            timed_out = $timedOut
            exit_code = $exitCode
            stdout = [Text.Encoding]::UTF8.GetString($stdoutTask.Result.Bytes)
            stderr = [Text.Encoding]::UTF8.GetString($stderrTask.Result.Bytes)
            output_overflow = $stdoutTask.Result.Overflow -or $stderrTask.Result.Overflow
            elapsed_ms = [long]$timer.ElapsedMilliseconds
            job_limit_kind = 'JOB_OBJECT_LIMIT_JOB_MEMORY'
            job_memory_limit_bytes = $memory.MemoryLimitBytes
            job_peak_memory_bytes = $memory.PeakJobMemoryBytes
            job_limit_flags = $memory.LimitFlags
            job_memory_limit_message_received = $memory.JobMemoryLimitMessageReceived
            job_memory_limit_event_process_id = $memory.LimitEventProcessId
            job_completion_messages = @($memory.CompletionMessages)
            job_assigned_before_worker_request = $jobAssignedBeforeRequest
            worker_process_exit_state = $exitState
            terminated_by_harness_timeout = $timedOut
            job_terminated = $timedOut
        }
    }
    finally {
        if ($process -and -not $process.HasExited) {
            try { $process.StandardInput.Close() } catch {}
            if ($job -ne [IntPtr]::Zero) {
                try { [CoinChangeJob]::Kill($job) } catch {}
            }
            try { $process.WaitForExit(3000) | Out-Null } catch {}
        }
        [CoinChangeJob]::Close($job, $port)
        $process.Dispose()
    }
}

$nonce = [IO.File]::ReadAllText('C:\fc-input\nonce.txt').Trim()
$hostTarget = [IO.File]::ReadAllText('C:\fc-input\host-target.txt').Trim()
$controlMode = [IO.File]::ReadAllText('C:\fc-input\controls.txt').Trim()
$runControls = $controlMode -in @('yes', 'memory-only')
$memoryOnly = $controlMode -eq 'memory-only'
$results = [ordered]@{
    schema = 2
    nonce = $nonce
    execution_mode = 'TRUSTED_RESOURCE_CONTROL_FIXTURES_ONLY'
    candidate_code_executed = $false
    fixture_subset = if ($memoryOnly) { 'JOB_MEMORY_LIMIT_ONLY' } else { 'FULL_TRUSTED_CONTROLS' }
}

try {
    if ($runControls) {
        if (-not $memoryOnly) {
            $tcp = [Net.Sockets.TcpClient]::new()
            try {
                $connect = $tcp.BeginConnect('1.1.1.1', 443, $null, $null)
                $connected = $connect.AsyncWaitHandle.WaitOne(1500) -and $tcp.Connected
                $results.network_disabled = -not $connected
                if ($connected) { $tcp.EndConnect($connect) }
            } catch { $results.network_disabled = $true }
            finally { $tcp.Dispose() }

            try {
                [IO.File]::WriteAllText($hostTarget, 'sandbox host-write fixture')
                $results.unmapped_host_write_blocked = $false
            } catch { $results.unmapped_host_write_blocked = $true }

            $timeout = Invoke-Worker 'timeout_tree' '{"mode":"timeout_tree"}' $null 1500
            $results.wall_timeout = $timeout
            $childPid = $null
            try { $childPid = ([string]$timeout.stdout | ConvertFrom-Json -ErrorAction Stop).child_pid } catch {}
            Start-Sleep -Milliseconds 250
            $results.timeout_child_pid = $childPid
            $results.timeout_child_gone = ($null -ne $childPid -and -not (Get-Process -Id $childPid -ErrorAction SilentlyContinue))
            $childInfo = $null
            try { $childInfo = [string]$timeout.stdout | ConvertFrom-Json -ErrorAction Stop } catch {}
            $results.timeout_child_in_job = ($null -ne $childInfo -and $childInfo.child_is_in_job -eq $true)

            $breakaway = Invoke-Worker 'breakaway_probe' '{"mode":"breakaway_probe"}' $null 5000
            $results.job_breakaway_probe = $breakaway

            $cpu = Invoke-Worker 'cpu_busy' '{"mode":"cpu_busy"}' $null 6000 10000000
            $results.job_cpu_limit = $cpu
        }

        $memory = Invoke-Worker 'memory_growth' '{"mode":"memory_growth"}' $null 20000
        $results.job_memory_limit = $memory
        $memoryResult = $null
        try { $memoryResult = [string]$memory.stdout | ConvertFrom-Json -ErrorAction Stop } catch {}
        $results.memory_fixture = $memoryResult
    }
    $results.trusted_control_output_mapping_writable = $true
} catch {
    $results.guest_error = $_.Exception.ToString()
}

$capture = Join-Path 'C:\fc-output' 'trusted-control-fixture-report.json'
[IO.File]::WriteAllText($capture, ($results | ConvertTo-Json -Depth 8 -Compress), [Text.UTF8Encoding]::new($false))
shutdown.exe /s /t 2 /f | Out-Null