# 🚀 React Native Android Setup - Step-by-Step

**Let's build your DailyMatch Android app!**

**Current Status:** Starting from scratch
**Estimated Time:** 2-3 hours to complete setup
**Then:** We'll build the first screen together!

---

## ✅ **Setup Checklist**

### **Phase 1: Install Prerequisites (1 hour)**

- [ ] 1. Install Node.js
- [ ] 2. Install Java Development Kit (JDK)
- [ ] 3. Install Android Studio
- [ ] 4. Configure Android SDK
- [ ] 5. Set up environment variables

### **Phase 2: Create Project (30 minutes)**

- [ ] 6. Create React Native project
- [ ] 7. Install dependencies
- [ ] 8. Run on emulator

### **Phase 3: Build First Screen (1 hour)**

- [ ] 9. Create Login screen
- [ ] 10. Connect to Flask API
- [ ] 11. Test login functionality

---

## 📦 **Step 1: Install Node.js** (10 minutes)

### **Download & Install:**

1. **Go to:** https://nodejs.org/

2. **Download:** 
   - Click "LTS" version (Long Term Support)
   - Currently: v20.x.x or v18.x.x
   - File will be: `node-v20.x.x-x64.msi`

3. **Install:**
   ```
   - Double-click the .msi file
   - Click "Next" → "Next" → "Next"
   - ✅ Check "Automatically install necessary tools"
   - Click "Install"
   - Wait 2-3 minutes
   - Click "Finish"
   ```

4. **Verify Installation:**
   ```powershell
   # Open NEW PowerShell window (important!)
   # Close old ones first
   
   node --version
   # Should show: v20.x.x
   
   npm --version
   # Should show: 10.x.x
   ```

**❗ IMPORTANT:** You MUST open a NEW terminal after installing Node.js!

---

## ☕ **Step 2: Install Java Development Kit** (15 minutes)

### **Option A: Adoptium (Recommended)**

1. **Go to:** https://adoptium.net/

2. **Download:**
   - Version: JDK 17 (LTS)
   - Operating System: Windows
   - Architecture: x64
   - Package Type: JDK
   - Click "Download"

3. **Install:**
   ```
   - Run the .msi installer
   - ✅ Check "Set JAVA_HOME variable"
   - ✅ Check "Add to PATH"
   - Click Install
   ```

4. **Verify:**
   ```powershell
   # Open NEW PowerShell
   java -version
   # Should show: openjdk version "17.x.x"
   ```

### **Option B: Oracle JDK**

If Adoptium doesn't work:
- Go to: https://www.oracle.com/java/technologies/downloads/#java17
- Download JDK 17
- Install with default settings

---

## 📱 **Step 3: Install Android Studio** (30 minutes)

### **Download:**

1. **Go to:** https://developer.android.com/studio

2. **Download:** 
   - Click "Download Android Studio"
   - File size: ~1 GB (be patient!)

### **Install:**

1. **Run installer**
   - Click "Next"

2. **Select Components:**
   - ✅ Android Studio
   - ✅ Android Virtual Device (AVD)
   - Click "Next"

3. **Installation Location:**
   - Default is fine: `C:\Program Files\Android\Android Studio`
   - Click "Next"

4. **Wait for installation** (5-10 minutes)

5. **First Launch:**
   - Choose "Standard" setup
   - Select theme (your choice)
   - Click "Next" → "Finish"
   - Wait for downloads (SDK, emulator, etc.) - 10-15 minutes

### **Configure Android SDK:**

1. **After installation completes:**
   - Open Android Studio
   - Click "More Actions" → "SDK Manager"

2. **SDK Platforms tab:**
   - ✅ Android 13.0 (Tiramisu) - API Level 33
   - ✅ Android 12.0 (S) - API Level 31
   - Click "Apply" → "OK"

3. **SDK Tools tab:**
   - ✅ Android SDK Build-Tools
   - ✅ Android Emulator
   - ✅ Android SDK Platform-Tools
   - ✅ Google Play services
   - Click "Apply" → "OK"

4. **Note the SDK Location:**
   - Usually: `C:\Users\YourName\AppData\Local\Android\Sdk`
   - You'll need this for environment variables!

---

## 🔧 **Step 4: Set Environment Variables** (10 minutes)

### **Add ANDROID_HOME:**

1. **Open System Environment Variables:**
   ```
   - Press Windows key
   - Type "environment variables"
   - Click "Edit the system environment variables"
   - Click "Environment Variables" button
   ```

2. **Create ANDROID_HOME:**
   ```
   - Under "User variables", click "New"
   - Variable name: ANDROID_HOME
   - Variable value: C:\Users\YourName\AppData\Local\Android\Sdk
     (Replace YourName with your actual username!)
   - Click "OK"
   ```

3. **Update PATH:**
   ```
   - Under "User variables", find "Path"
   - Click "Edit"
   - Click "New" and add each of these lines:
   
   %ANDROID_HOME%\platform-tools
   %ANDROID_HOME%\emulator
   %ANDROID_HOME%\tools
   %ANDROID_HOME%\tools\bin
   
   - Click "OK" → "OK" → "OK"
   ```

4. **Restart Computer** (to apply changes)

5. **Verify:**
   ```powershell
   # After restart, open PowerShell
   
   echo $env:ANDROID_HOME
   # Should show: C:\Users\YourName\AppData\Local\Android\Sdk
   
   adb version
   # Should show: Android Debug Bridge version x.x.x
   ```

---

## 🎉 **Step 5: Create React Native Project** (15 minutes)

### **Now the fun part!**

```powershell
# 1. Create a folder for mobile app (not in dating app folder!)
cd C:\Users\Pratham\
mkdir DailyMatchMobile
cd DailyMatchMobile

# 2. Create React Native project
npx react-native init DailyMatchApp

# This will:
# - Download React Native template
# - Install dependencies
# - Create Android project
# - Take 5-10 minutes

# 3. Navigate to project
cd DailyMatchApp

# 4. Check project structure
dir
# Should see: android/, ios/, src/, App.tsx, package.json
```

---

## 📱 **Step 6: Create Android Emulator** (10 minutes)

### **In Android Studio:**

1. **Open AVD Manager:**
   - Tools → Device Manager (or AVD Manager)

2. **Create Virtual Device:**
   - Click "Create Device"

3. **Select Hardware:**
   - Choose "Pixel 5" (good balance)
   - Click "Next"

4. **Select System Image:**
   - Download "Tiramisu" (API 33) if not already
   - Select it
   - Click "Next"

5. **Configure AVD:**
   - AVD Name: "Pixel_5_API_33"
   - Click "Finish"

---

## 🚀 **Step 7: Run Your First React Native App!** (5 minutes)

```powershell
# Make sure you're in project folder
cd C:\Users\Pratham\DailyMatchMobile\Dai lyMatchApp

# Start Metro bundler (JavaScript bundler)
npm start

# In ANOTHER PowerShell window:
npx react-native run-android

# This will:
# 1. Start Android emulator (if not running)
# 2. Build the app
# 3. Install on emulator
# 4. Launch the app
# 
# First time: 10-15 minutes
# Later: 2-3 minutes
```

### **What You Should See:**

1. Emulator boots up (Android phone on screen)
2. App installs
3. App opens showing "Welcome to React Native"
4. **SUCCESS!** 🎉

---

## 🐛 **Common Issues & Fixes**

### **Issue: "Android SDK not found"**
```powershell
# Check ANDROID_HOME
echo $env:ANDROID_HOME

# If empty, environment variables not set correctly
# Go back to Step 4
```

### **Issue: "No connected devices"**
```powershell
# Start emulator manually:
emulator -avd Pixel_5_API_33

# Wait for it to boot, then run:
npx react-native run-android
```

### **Issue: "Metro bundler port already in use"**
```powershell
# Kill the process:
npx react-native start --reset-cache
```

### **Issue: Build fails**
```powershell
# Clean and rebuild:
cd android
./gradlew clean
cd ..
npx react-native run-android
```

---

## ✅ **Verification Checklist**

Before moving to next phase, verify:

- [ ] `node --version` works
- [ ] `npm --version` works
- [ ] `java -version` works
- [ ] `adb version` works
- [ ] Android Studio opens
- [ ] Emulator boots up
- [ ] React Native app runs and shows "Welcome to React Native"

**If all ✅, you're ready to build DailyMatch!**

---

## 📞 **Need Help?**

### **If stuck on:**

**Node.js installation**
- Make sure you downloaded from nodejs.org
- Close ALL terminals and open new one
- Try restarting computer

**Android Studio**
- Takes time! Downloads are large
- Make sure you have 10GB+ free space
- Don't skip SDK downloads

**Environment Variables**
- Make sure ANDROID_HOME path is exact
- No extra spaces
- Restart computer after setting

**Emulator won't start**
- Check BIOS virtualization is enabled
- Try creating new AVD with different Android version
- Check Windows Hyper-V settings

---

## 🎯 **Next Steps (After Setup Complete)**

Once you have "Welcome to React Native" running:

1. **I'll help you:**
   - Create API service (connect to Flask)
   - Build Login screen
   - Build Signup screen
   - Test authentication
   - Build Swipe cards (matches!)
   - Add chat

2. **Timeline:**
   - Week 1: Auth + Profile
   - Week 2: Matches + Chat
   - Week 3: Polish + Launch

---

## 💡 **Tips**

- ✅ Keep Android Studio open while developing
- ✅ Keep Metro bundler running
- ✅ Use emulator keyboard shortcuts (Ctrl+M for menu)
- ✅ Hot Reload: Press 'R' twice in emulator to reload
- ✅ If stuck, Google the error - React Native community is very helpful!

---

## 📸 **What Success Looks Like**

After setup, you should see:
```
✅ Emulator running (Android phone screen)
✅ Terminal showing "Metro bundler running" 
✅ App showing "Welcome to React Native"
✅ When you edit App.tsx and save, app updates automatically
```

**This means you're ready to build DailyMatch!** 🎉

---

**Start with Step 1 (Install Node.js) and let me know when you're done!**

I'll be here to help if you get stuck at any step. Just tell me:
- "Step X done" - and I'll guide you to next step
- "Stuck on Step X" - and I'll help troubleshoot

**Let's do this!** 💪📱
