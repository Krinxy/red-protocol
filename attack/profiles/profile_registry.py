# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-22
# ---
from attack.profiles.targetconfig import TargetConfig


class ProfileRegistry:
    def __init__(self):
        self.profiles = {"local": TargetConfig()}

    def get_profile(self, name: str) -> TargetConfig:
        return self.profiles[name]
