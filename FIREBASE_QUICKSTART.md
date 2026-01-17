# Firebase Quick Start Checklist

Follow these steps to complete Firebase integration:

## ✅ Completed (Automatic)
- [x] Firebase configuration module created
- [x] Firebase Authentication helpers created
- [x] Firebase Cloud Messaging helpers created
- [x] Database migration completed (device_tokens table)
- [x] Flask app updated with Firebase routes
- [x] Frontend templates updated with Firebase SDK
- [x] Notification endpoints added
- [x] Firebase Admin SDK installed

## 🔧 Manual Setup Required

### Step 1: Create Firebase Project (~5 minutes)
1. Go to https://console.firebase.google.com/
2. Click **"Add project"**
3. Name it: `MediCheck`
4. Accept terms and click **"Create project"**

### Step 2: Enable Authentication (~2 minutes)
1. Go to **Build** → **Authentication**
2. Click **"Get Started"**
3. Enable **Email/Password** sign-in
4. (Optional) Enable **Google** sign-in
5. Click **"Save"**

### Step 3: Enable Cloud Messaging (~3 minutes)
1. Go to **Build** → **Cloud Messaging**
2. Click **"Get started"**
3. Note down **Server Key** and **Sender ID**
4. Click **"Generate key pair"** for VAPID key
5. Copy the VAPID key

### Step 4: Get Service Account Key (~2 minutes)
1. Go to **Project Settings** (gear icon)
2. Go to **Service accounts** tab
3. Click **"Generate new private key"**
4. Download the JSON file
5. Rename to `firebase-service-account.json`
6. Place in project root: `medical_disease_prediction/`

### Step 5: Get Web App Configuration (~2 minutes)
1. Go to **Project Settings** → **General**
2. Scroll to **"Your apps"**
3. Click **</>** (Web icon)
4. Name: `MediCheck Web`
5. Click **"Register app"**
6. Copy the Firebase config values

### Step 6: Configure Environment Variables (~3 minutes)

Create a `.env` file in project root OR update `firebase_config.py`:

```env
FIREBASE_API_KEY=your_api_key_here
FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_STORAGE_BUCKET=your-project.appspot.com
FIREBASE_MESSAGING_SENDER_ID=your_sender_id
FIREBASE_APP_ID=your_app_id
FIREBASE_MEASUREMENT_ID=your_measurement_id
FIREBASE_VAPID_KEY=your_vapid_key
```

### Step 7: Update .gitignore (~1 minute)

Add to `.gitignore`:
```
firebase-service-account.json
.env
```

### Step 8: Test Integration (~5 minutes)

1. Start the Flask app:
   ```bash
   python enhanced_medical_app.py
   ```

2. Open browser: `http://localhost:5002/home`

3. Check browser console:
   - Should see: "Firebase initialized successfully"
   - Should see: "Notification permission granted" (if you allow)

4. Test Firebase config endpoint:
   ```bash
   curl http://localhost:5002/api/firebase/config
   ```

5. Expected response:
   ```json
   {
     "config": { ... },
     "vapidKey": "your_vapid_key",
     "enabled": true
   }
   ```

## 📱 Testing Features

### Test Authentication:
1. Register a new user via Firebase
2. Login with Firebase
3. Check session is set correctly

### Test Notifications:
1. Register/login a user
2. Device token should auto-save
3. Send test notification:
   ```bash
   curl -X POST http://localhost:5002/api/notify/user \
     -H "Content-Type: application/json" \
     -d '{"user_id": 1, "title": "Test", "body": "Test notification"}'
   ```

## 🎯 Success Indicators

✅ Firebase shows as enabled in `/api/firebase/config`
✅ Browser console shows "Firebase initialized successfully"
✅ Notification permission is granted
✅ Device token is saved to database
✅ Notifications are received in browser

## 🐛 Troubleshooting

### Issue: "Firebase is not enabled"
**Fix:** Ensure `firebase-service-account.json` exists in project root

### Issue: "Notification permission denied"
**Fix:** Users must manually grant permission in browser settings

### Issue: "Device token not saved"
**Fix:** Check browser console for errors, verify VAPID key

### Issue: "Import error: firebase_admin"
**Fix:** Run `pip install firebase-admin`

## 📚 Additional Resources

- Full Setup Guide: `FIREBASE_SETUP_GUIDE.md`
- Firebase Documentation: https://firebase.google.com/docs
- Firebase Console: https://console.firebase.google.com/

---

**Estimated Total Time:** 20-30 minutes

**Ready to use Firebase after completing Steps 1-7!**
