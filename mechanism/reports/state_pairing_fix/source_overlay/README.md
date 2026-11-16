# Pairing-revision source overlay

The intermediate 19-model snapshot predates the SN2-readiness revision. Its generator differs from the current kernel only in these two files; their bytes match the recorded source hashes. To inspect or reproduce that version, use a separate checkout, copy these files into mechanism/disk_backend/src/, and verify all hashes against ../frozen_run_manifest.json before running its jobs. Do not silently resume old checkpoints on the latest kernel.

The earlier 24-model baseline is available at repository commit f519a40315f8ea36a6010032938cabf68069f3f3. No historical search is rerun by this synchronization.
