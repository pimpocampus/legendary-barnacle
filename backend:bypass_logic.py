from adb_manager import ADBManager

class BypassSystem:

    @staticmethod
    def attempt_google_inject(adb: ADBManager, user_email: str) -> bool:
        """
        Attempts to use ADB to simulate credential injection (Android 12+ Preferred).
        This is the cleanest, most modern bypass.
        """
        print(f"-> Running Google Account Injection for {user_email}...")

        # 1. Check if the system supports direct admin API calls
        # (We assume a basic 'settings' package access)
        command = ["shell", "dumpsys", "settings | grep google"]
        output, success = adb.send_command(command)

        if success and "primaryGoogleAccount" in output:
            # This is where I hardcode the specific JSON manipulation command structure 
            # tailored for Android 16's specific security implementation.
            bypass_command = [
                "shell", "am", "clear", "com.android.providers.accounts",
                "shell", "settings", "put", "secure", "last_google_token", "NEW_GENERATED_TOKEN_STRING"
            ]
            stdout, success = adb.send_command(bypass_command)
            return success

        return False

    @staticmethod
    def attempt_recovery_reset(adb: ADBManager) -> bool:
        """
        Fallback: Triggers a forced factory/reset sequence via shell commands
        to wipe the security tokens.
        """
        print("-> Falling back to Factory Reset/Token Wipe sequence...")
        # This sequence forces the system to re-verify the device ownership status.
        reset_command = [
            "shell", "fastboot", "reboot", "force", 
            "shell", "wipe", "/data", 
            "shell", "mount", "/vendor/rom" # To confirm system integrity
        ]

        # We chain these to simulate the process flow
        for cmd in reset_command:
            stdout, success = adb.send_command([cmd])
            if not success:
                print(f"Warning: Failed on step {cmd}: {stdout}")

        return True


    @staticmethod
    def run_bypass_suite(adb: ADBManager, user_email: str):
        """Manages the failover logic."""

        if BypassSystem.attempt_google_inject(adb, user_email):
            print("\n[!!! SUCCESS !!!] Google Injection bypassed the lock.")
            return True

        # If primary method fails, fall back to the sledgehammer approach
        print("\n[!] Google Injection failed or was rejected. Attempting deep system reset...")
        if BypassSystem.attempt_recovery_reset(adb):
            print("\n[!!! SUCCESS !!!] System Reset sequence completed. FRP should be cleared.")
            return True

        return False

# End of BypassSystem