"""Holder registry. To add a design, write a Holder subclass in this folder and
add it to HOLDERS (see .kiro/skills/add-holder-design/SKILL.md)."""
from ..config import ConfigError
from .classic import Classic
from .rail import Rail
from .vertical import Vertical

HOLDERS = {cls.info.key: cls for cls in (Classic, Vertical, Rail)}


def get_holder(key, options, profile):
    if key not in HOLDERS:
        raise ConfigError("unknown holder %r. Choose one of: %s" % (key, ", ".join(HOLDERS)))
    return HOLDERS[key](options, profile)
