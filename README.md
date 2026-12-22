# Android Root Guide

বাংলাভাষী AI agent-এর জন্য Android rooting support skill। OnePlus 11-কে কেন্দ্র করে bootloader, Magisk, ADB/Fastboot, OTA, bootloop এবং stock restore troubleshooting দেওয়া হয়েছে।

## What this skill does

- ফোনের model, build, region, slot এবং বর্তমান boot mode আগে যাচাই করে
- OnePlus 11-এর `init_boot.img` ভিত্তিক Magisk workflow আলাদা করে
- unlock, unroot এবং relock-এর আগে data-loss ও brick-risk checks চালায়
- bootloop, OTA root loss, `waiting for device`, verification failure এবং Qualcomm 9008 অবস্থার জন্য escalation পথ দেয়
- অফিসিয়াল firmware ও নির্মাতার সমর্থিত recovery-কে অগ্রাধিকার দেয়

## Install

এই repository-র `SKILL.md` ফাইলটি আপনার agent-এর skills directory-তে রাখুন। Skill metadata-র নাম `android-root-guide`।

## Safety scope

এই skill FRP, screen-lock, carrier বা enterprise restriction bypass শেখায় না। Unknown image, cross-region firmware, partition erase বা সন্দেহজনক relock অবস্থায় এটি থামবে এবং official service path দেখাবে।

## Primary references

- [OnePlus Support](https://www.oneplus.com/support)
- [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools)
- [Android bootloader documentation](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking)
- [Magisk installation guide](https://topjohnwu.github.io/Magisk/install.html)

## License

MIT. See [LICENSE](LICENSE).
