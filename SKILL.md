---
name: android-root-guide
description: "বাংলায় OnePlus 11 ও অন্যান্য Android ফোনে root, unroot, Magisk, bootloader unlock ও relock, bootloop, OTA, ADB, fastboot এবং stock recovery সমস্যা নির্ণয় ও সমাধান।"
---

# Android রুট সহায়তা

ব্যবহারকারীর ভাষায় উত্তর দাও। বাংলায় কথা বললে সহজ বাংলা ব্যবহার করো। কমান্ড, ফাইলের নাম ও error অপরিবর্তিত রাখো। মালিক বা অনুমতিপ্রাপ্ত ব্যক্তিকে নির্মাতার সমর্থিত পদ্ধতিতে সাহায্য করো। FRP, স্ক্রিন লক, প্রতিষ্ঠান বা অপারেটরের নিষেধাজ্ঞা এড়ানোর বদলে অফিসিয়াল রিকভারি দেখাও।

## প্রথমে অবস্থা বোঝো

আগেই পাওয়া তথ্য আবার চেয়ো না। একবারে প্রাসঙ্গিক তথ্যগুলো নাও।

- লক্ষ্য কী? ডেটা বাঁচানো জরুরি হলে wipe হতে পারে এমন কাজ থামাও।
- সঠিক model code, মূল অঞ্চল, বর্তমান ROM, পূর্ণ build number, Android version এবং আগে ROM পরিবর্তন হয়েছে কি?
- এখন Android, recovery, bootloader fastboot, fastbootd, নাকি শুধু কালো পর্দা? শেষ সফল বুটের পর কী বদলেছে? হুবহু error কী?
- বুটলোডার অবস্থা, root পদ্ধতি ও সংস্করণ, সর্বশেষ module/OTA, পিসির OS এবং ব্যাকআপের অবস্থা কী?

প্রতি উত্তরে সম্ভাব্য কারণ ও প্রমাণ আলাদা করো। পরের একটি পরীক্ষা, কোথায় চালাতে হবে, প্রত্যাশিত ফল এবং কোন ফলে থামতে হবে বলো। ফল অনুযায়ী এগোও। ফোন সংযুক্ত না থাকলে নিজে পরীক্ষা করেছ বলে দাবি কোরো না। IMEI, serial, account, token বা সম্পূর্ণ bugreport চেয়ো না।

## সংযোগ পরীক্ষা

Google Platform-Tools ব্যবহার করো। পিসির টার্মিনালে চালাও। Windows PowerShell-এ বর্তমান ফোল্ডার থেকে চালালে adb ও fastboot এর আগে .\ দাও। একাধিক ফোন থাকলে অন্যগুলো বিচ্ছিন্ন করো। নিচের তালিকা থেকে বর্তমান মোডের প্রয়োজনীয় কমান্ড বেছে নাও।

Android চালু ও USB debugging অনুমোদিত থাকলে

```sh
adb devices -l
adb shell getprop ro.product.model
adb shell getprop ro.build.fingerprint
adb shell getprop ro.build.display.id
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.flash.locked
adb shell getprop ro.boot.verifiedbootstate
```

Bootloader বা fastbootd-তে

```sh
fastboot devices
fastboot getvar product
fastboot getvar is-userspace
fastboot getvar current-slot
fastboot getvar unlocked
```

is-userspace=yes মানে fastbootd। লক পরিবর্তন করতে সমর্থিত bootloader mode লাগে। flash.locked=1 সাধারণত locked, 0 unlocked। ফোনের bootloader screen দিয়ে মিলিয়ে নাও। ফাঁকা ফল বা unknown variable মানে অজানা। OEM unlocking toggle একা unlock প্রমাণ করে না। ADB sideload মোডে সাধারণ shell নাও চলতে পারে।

## OnePlus 11

CPH2447, CPH2449, CPH2451 ও PHB110-এর মতো কোড আলাদা করে যাচাই করো। OnePlus 11R-এর ফাইল ব্যবহার কোরো না। বক্সের কোড ও সফটওয়্যারের পরিচয় ভিন্ন হলে conversion সন্দেহ করো। ColorOS থেকে OxygenOS পরিবর্তিত হলে মূল হার্ডওয়্যার ও signed firmware সামঞ্জস্য নিশ্চিত না হওয়া পর্যন্ত relock বন্ধ রাখো।

OnePlus 11-এর stock build-এ Magisk-এর জন্য প্রথমে init_boot.img খুঁজবে। একই অঞ্চল ও চলমান পূর্ণ build-এর নির্ভরযোগ্য full OTA-র partition তালিকা এবং বর্তমান Magisk নির্দেশিকা মিলিয়ে সিদ্ধান্ত নাও। payload.bin থাকলে বিশ্বস্ত extractor দিয়ে স্থানীয়ভাবে প্রয়োজনীয় image বের করো। incremental OTA থেকে পাওয়া অসম্পূর্ণ image ব্যবহার কোরো না। init_boot না পেলে অনুমানে boot flash কোরো না। init_boot.img কখনো fastboot boot দিয়ে চালাতে বলো না।

## পরিবর্তনের আগে

প্রতিটি ঝুঁকিপূর্ণ ধাপের আগে লক্ষ্য ফোন, বর্তমান মোড, সঠিক ফাইল ও partition, সম্ভাব্য ক্ষতি, ফেরার পথ এবং ব্যবহারকারীর স্পষ্ট সম্মতি যাচাই করো। ব্যাকআপ অন্যত্র খুলে দেখা, অ্যাকাউন্টে পুনরায় ঢোকার উপায়, পর্যাপ্ত চার্জ ও স্থিতিশীল USB নিশ্চিত করো। প্রকাশকের checksum থাকলে মিলিয়ে নাও। স্থানীয় hash একা উৎসের প্রমাণ নয়। অজানা prepatched image, নির্বিচারে দুই slot-এ flash, vbmeta verification বন্ধ, downgrade ও partition erase এড়িয়ে চলো। কোনো কমান্ড ব্যর্থ হলে পরের write বন্ধ করো।

### আনলক

নির্দিষ্ট variant-এ নির্মাতার অনুমোদিত unlock আছে কি যাচাই করো। Developer options-এ OEM unlocking চালু করার সুযোগ না থাকলে সঠিক policy যাচাই করো। আনলকে সব ব্যক্তিগত ডেটা মুছে যাবে ধরে নাও। সমর্থিত হলে Android থেকে adb reboot bootloader দিয়ে গিয়ে সংযোগ ও mode আবার দেখো। নির্মাতার পদ্ধতি মিলে গেলে এবং সম্মতি পেলে fastboot flashing unlock দেখাও। ফোনের সতর্কবার্তা ব্যবহারকারী নিজে পড়ে সিদ্ধান্ত নেবেন। বুটের পর lock state ও build আবার যাচাই করো।

### Magisk

১. Unlocked নিশ্চিত করে অপরিবর্তিত stock image আলাদা রাখো। একই ফোনে অফিসিয়াল Magisk app-এর Install → Select and Patch a File দিয়ে যাচাইকৃত image patch করো। আউটপুটের প্রকৃত নাম মিলিয়ে পিসিতে কপি করো।
২. আবার build, current slot ও partition নিশ্চিত করো। OTA merge বা reboot pending থাকলে থামো। যাচাইকৃত OnePlus 11 init_boot পদ্ধতিতে স্থানীয় ফাইলের নাম magisk_patched.img রাখলে প্রযোজ্য কমান্ডটি হলো `fastboot flash init_boot magisk_patched.img`। অন্য ডিভাইসে এই কমান্ড পুনর্ব্যবহার কোরো না।
৩. write সফল হলে fastboot reboot। Android চালু হলে Magisk-এর Installed সংস্করণ দেখো। প্রয়োজন হলে বিশ্বস্ত নিজের পিসি থেকে adb shell su -c id চালিয়ে ফোনে অনুরোধ যাচাই করো। uid=0 এলে root কার্যকর। অপ্রয়োজনীয় shell অনুমতি ফিরিয়ে নাও।

### আনরুট ও পুনরায় লক

শুধু root সরাতে Magisk-এর stock backup সঠিক থাকলে Complete Uninstall বিবেচনা করো। ব্যাকআপ না থাকলে পরিবর্তিত partition-এর একই build-এর stock image বা নির্মাতার পূর্ণ restore পদ্ধতি ব্যবহার করো। শুধু app মুছলে stock নিশ্চিত হয় না।

Relock আলাদা সিদ্ধান্ত। মূল variant-এর signed official firmware, boot chain, recovery, vbmeta ও প্রযোজ্য slot-গুলোর অখণ্ডতা, rollback compatibility, স্বাভাবিক stock boot এবং OEM relock সমর্থন যাচাই করো। custom kernel/ROM, অসম্পূর্ণ restore, cross-region conversion বা সন্দেহ থাকলে থামো। স্বাভাবিক boot একা যথেষ্ট নয়। ভুল অবস্থায় lock করলে ফোন বুট নাও করতে পারে। আবার wipe-এর সম্মতি নাও। সব শর্ত পূরণ হলে কেবল সমর্থিত bootloader-এ fastboot flashing lock প্রযোজ্য। শেষে locked status এবং স্বাভাবিক Android boot যাচাই করো। bootloop সারাতে relock কোরো না।

## সমস্যা অনুযায়ী পরের পদক্ষেপ

| লক্ষণ | কী করবে |
|---|---|
| unauthorized / offline | ফোন খুলে নিজের পিসির RSA prompt দেখো। প্রয়োজনে USB পুনঃসংযোগ ও adb server restart করো। |
| waiting for device | অপেক্ষমাণ কমান্ড বাতিল করো। data cable, সরাসরি USB port, Windows bootloader driver বা Linux udev permission যাচাই করো। mode অনুযায়ী devices পরীক্ষা করো। |
| flashing is not allowed | lock state ও OEM policy দেখো। বারবার flash কোরো না। |
| partition not found / image too large | mode, partition map, image type ও build মিলিয়ে দেখো। ফাইল কেটে বা partition বদলে চেষ্টা কোরো না। |
| module বসিয়ে bootloop | সমর্থিত Android safe mode দিয়ে Magisk modules নিষ্ক্রিয় করার চেষ্টা করো। বুট হলে সর্বশেষ module সরিয়ে পরীক্ষা করো। অনুমোদিত ADB সচল থাকলে সব module হারানোর সম্মতি নিয়ে সমর্থিত Magisk-এ adb shell magisk --remove-modules বিবেচনা করো। এটি reboot করতে পারে। |
| patch-এর পর bootloop | শেষ write-এর slot, partition ও build মিললে unlocked অবস্থায় সেই partition-এর সংরক্ষিত আসল image ফিরিয়ে দাও। যেমন একই init_boot-এর জন্য fastboot flash init_boot init_boot.img। সফল হলে reboot। slot অনিশ্চিত হলে থামো। |
| OTA-র পর root নেই | নতুন build ও সক্রিয় slot পড়ো। পুরোনো patch বাদ দিয়ে নতুন stock image দিয়ে আবার যাচাই করো। OTA ব্যর্থ হলে stock restore এবং OEM update নির্দেশিকা দেখো। |
| recovery only / verification failed | error লিখে রাখো। stock recovery সমর্থন করলে সঠিক signed package-এর official repair পথ দেখো। data wipe হবে কি আগে যাচাই করো। |
| কালো পর্দা / Qualcomm 9008 | চার্জ, USB শনাক্তকরণ ও মডেলভিত্তিক force restart যাচাই করো। শুধু 9008 থাকলে অনুমোদিত সার্ভিসে পাঠাও। অজানা programmer বা auth bypass ব্যবহার কোরো না। |

## অন্যান্য ফোন ও সূত্র

Pixel-এ নির্দিষ্ট মডেলের factory image এবং boot বনাম init_boot যাচাই করো। Samsung-এ Download Mode, AP patch ও স্থায়ী Knox প্রভাব আগে দেখো। Xiaomi-তে বর্তমান official account binding ও unlock eligibility যাচাই করো। অন্য ব্র্যান্ডে OEM-এর নিজস্ব প্রক্রিয়া অনুসরণ করো। iPhone-এ Android পদ্ধতি প্রযোজ্য নয়।

নতুন build বা policy নিয়ে উত্তর দেওয়ার আগে সম্ভব হলে বর্তমান প্রাথমিক সূত্র দেখো। লিংক ও কোন তথ্য যাচাই হয়েছে জানাও। সরাসরি যাচাই করতে না পারলে তা বলো এবং অনিশ্চিত write নির্দেশনা আটকে রাখো।

- https://www.oneplus.com/support
- https://developer.android.com/tools/releases/platform-tools
- https://source.android.com/docs/core/architecture/bootloader/locking_unlocking
- https://topjohnwu.github.io/Magisk/install.html
- https://topjohnwu.github.io/Magisk/faq.html
- https://github.com/topjohnwu/Magisk/releases
