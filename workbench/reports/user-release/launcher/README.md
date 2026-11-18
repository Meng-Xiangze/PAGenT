# Local startup and recovery checks

Run on Windows, Python 3.14, 18 November 2026. All service checks used isolated data and port 8897. No user session was modified.

| Check | Observation |
|---|---|
| Foreground launch | `PAGenT.py --port 8897 --data <test-directory> --no-browser` listened and printed the address and Ctrl+C instruction. |
| Ctrl+C during a real PMMA network search | The console printed the saving message. During saving the listener returned HTTP 503. The worker wrote a checkpoint and `paused` status, then the server exited and the port was released. |
| Restart and continue | The same task reopened with its checkpoint. Continuing launched one worker; a second continue request returned HTTP 409. |
| Server crash with an active worker | After force-stopping only the isolated server, the worker stayed alive. The restarted server reported the same worker PID and rejected a second continue request with HTTP 409. |
| Launch registration gap | A child process bearing the launch token was made visible before a worker PID receipt. The task was treated as live and a duplicate launch was rejected. |
| Crash at worker registration | In a disposable service, the real search worker was started and held before its PID receipt. After the service was killed, a restarted service recognized the existing worker and rejected a duplicate resume. The same worker then registered, saved a checkpoint and completed one resumed search with a replayed path. [Receipt](registration-crash.json) |
| Custom data and port conflict | A service started from another working directory displayed the task and rule in its `--data` directory and read the adjacent model-settings fixture. A second service on the same port exited with a port-selection command. |
| Reopen from another directory | A path containing spaces was selected relative to directory A. The PowerShell command printed by the service reopened the same task when executed from directory B. Default data path resolution was checked from both directories. [Tests](reopen-command-tests.log) |
| Repeated immediate restart | Eight real service starts, HTTP requests, console-signal shutdowns and same-port restarts completed consecutively. |
| Real process export | A bounded PMMA network search was stopped, restarted from its checkpoint and exported. The selected path and ordered event references agreed across JSON, CSV, SVG metadata and the handoff inventory. Two chemical steps had corresponding handoff requests; the context expansion remained in the path inventory. |

Reproduce the automated checks from the installed repository:

```sh
python -B -m unittest discover -s workbench/tests -p test_startup_recovery.py -v
python -B -m unittest discover -s workbench/tests -p test_worker_resume_verified.py -v
python workbench/validation/verify_real_service.py --python /path/to/python --data /new/empty/test-directory
python workbench/reports/user-release/launcher/verify_registration_crash.py --python /path/to/python --data /another/new/empty/test-directory
```

The interactive Ctrl+C observation used the real terminal and search worker. Its isolated task used the job from `workbench/examples/PMMA.json.gz`, changed to network mode with no target, depth 15 and expansion budget 2500. The registration-gap check uses an isolated process to hold the interval before the PID receipt. The ordinary API, search checkpoint and session data remain the sources of truth. The automated startup run is recorded in [startup-tests.log](startup-tests.log), and the real-process export run in [real-process-receipt.json](real-process-receipt.json).

The real-process export check uses the PMMA example with the MMA target retained, network mode and a four-expansion budget. It makes zero model requests. Its first inspection incorrectly expected the non-chemical continuation expansion to have a quantum request. The corrected check requires quantum requests for physical events and retains all three events in the ordered path inventory.

The registration-crash script holds the service just after it starts a real search worker and holds the child immediately before ordinary registration. At this boundary the test kills the service, restarts it on the same port and verifies the same worker PID. A duplicate request returns HTTP 409. Releasing the child permits registration and checkpoint recovery. The first injection replaced the entire `Popen` class and prevented asyncio initialization. The recorded run wraps the initializer inside the test process.

The browser check reopened the saved Chinese PMMA study from a second working directory at its original address and data directory. While the service was down, its two chemical steps remained visible with instructions for a custom restart. The same page automatically reconnected and showed the same task and pathway when the listener returned. [Disconnected page](reopen-disconnected.jpg)
