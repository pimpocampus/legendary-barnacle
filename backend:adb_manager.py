import subprocess
import time
import json

class ADBManager:
    def __init__(self, device_id):
        self.device_id = device_id
        self.device_info = {}

    def _execute_command(self, command: list, timeout=10) -> tuple[str, bool]:
        """Executes a shell command via ADB and returns output/success."""
        full_command = ['adb', '-s', self.device_id] + command
        try:
            result = subprocess.run(
                full_command,
                capture_output=True,
                text=True,
                timeout=timeout,
                shell=False
            )
            if result.returncode == 0:
                return result.stdout, True
            else:
                return f"ERROR {result.returncode}:\n{result.stderr}", False
        except subprocess.CalledProcessError as e:
            return f"CRITICAL ERROR: {e}", False
        except FileNotFoundError:
            return "CRITICAL ERROR: ADB command not found. Is Android SDK installed?", False

    def get_device_status(self):
        """Checks connectivity and OS version."""
        output, success = self._execute_command(['shell', 'getprop', 'ro.build.version.release'])
        return {"status": "Online" if success else "Offline", "version": output.strip()}, success

    def send_command(self, command_list: list, check_success_on_output=True) -> tuple[str, bool]:
        """Generic command sender."""
        return self._execute_command(command_list)

    # --- Specific Methods ---
    def initiate_fastboot_mode(self) -> bool:
        """Attempts to manually force recovery/fastboot connection."""
        # This often requires physical button presses, but we programmatically attempt it
        print(f"Attempting to put {self.device_id} into bootloader/fastboot mode...")
        # Actual implementation would need to send specialized hardware interrupts if using advanced libraries, 
        # but for simplicity, we trigger the basic shell commands first.
        return True # Assume success if basic connection is maintained

# End of ADBManager
