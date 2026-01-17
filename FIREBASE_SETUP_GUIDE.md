# Firebase Setup Guide for MediCheck

This guide will help you set up Firebase Authentication and Cloud Messaging for the MediCheck medical application.

---

## Prerequisites

- A Google account
- Basic understanding of Firebase console

---

## Step 1: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click **"Add project"**
3. Enter project name: `MediCheck`
4. Accept Firebase terms and click **"Create project"**
5. Wait for project creation to complete

---

## Step 2: Enable Authentication

1. Go to **Build** → **Authentication** in the left sidebar
2. Click **"Get Started"**
3. Enable **Email/Password** sign-in method:
   - Click **Email/Password**
   - Enable it
   - Click **"Save"**
4. Enable **Google** sign-in method (optional):
   - Click **Google**
   - Enable it
   - Add your project support email
   - Click **"Save"**

---

## Step 3: Enable Cloud Messaging

1. Go to **Build** → **Cloud Messaging** in the left sidebar
2. Click **"Get started"**
3. Note down the **Server Key** and **Sender ID** (for backend)
4. For web push, you'll need to generate a **VAPID key pair**:
   - Click **"Generate key pair"**
   - Copy the VAPID key (for frontend)

---

## Step 4: Get Service Account Key

1. Go to **Project Settings** (gear icon near top left)
2. Go to **Service accounts** tab
3. Click **"Generate new private key"**
4. Download the JSON file
5. Rename it to `firebase-service-account.json`
6. Place it in the root of your project (`medical_disease_prediction/`)

**⚠️ IMPORTANT:** Keep this file secure! Never commit it to version control.

---

## Step 5: Get Web App Configuration

1. Go to **Project Settings** → **General** tab
2. Scroll down to **"Your apps"** section
3. Click **</>** (Web icon) to add a web app
4. Enter app name: `MediCheck Web`
5. Check **"Also set up Firebase Hosting"** (optional)
6. Click **"Register app"**
7. Copy the Firebase SDK configuration snippet
8. Click **"Continue to console"**

---

## Step 6: Update Environment Variables

Create a `.env` file in your project root or set the following environment variables:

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

**Alternative:** Use the `firebase-service-account.json` file directly (already done in `firebase_config.py`).

---

## Step 7: Install Firebase Admin SDK

```bash
pip install firebase-admin
```

---

## Step 8: Database Migration

Run the database migration script to add the `device_tokens` table:

```bash
python add_device_tokens_table.py
```

---

## Step 9: Update Flask App Configuration

The Flask app (`enhanced_medical_app.py`) has already been updated with Firebase integration. Just ensure:

1. Firebase imports are present
2. Firebase is initialized at startup
3. New routes are available:
   - `/api/firebase/config` - Get Firebase config
   - `/api/firebase/login` - Firebase login
   - `/api/firebase/register` - Firebase registration
   - `/api/firebase/register-doctor` - Doctor registration
   - `/api/device-token` - Save device token

---

## Step 10: Frontend Integration

The frontend templates (`enhanced_home.html`, `doctor_dashboard.html`) have been updated with Firebase SDK.

### Features Added:
- Firebase Authentication (Email/Password, Google OAuth)
- Push notification permission request
- Device token registration
- Real-time notification listening

---

## Step 11: Test Firebase Integration

### Test Authentication:

1. Start your Flask app:
   ```bash
   python enhanced_medical_app.py
   ```

2. Open browser and go to `http://localhost:5000/home`

3. Check browser console:
   - Should see: "Firebase initialized successfully"
   - Should see: "Notification permission granted" (if you allow)

4. Try logging in with Firebase (if enabled)

### Test Notifications:

1. Make sure Firebase is enabled in `firebase_config.py`
2. Register a user and log in
3. Device token should be saved automatically
4. Use notification functions to send test notifications

---

## Step 12: Add Firebase to `.gitignore`

Add these lines to your `.gitignore`:

```
firebase-service-account.json
.env
```

---

## Troubleshooting

### Issue: "Firebase is not enabled"

**Solution:** Ensure `firebase-service-account.json` exists in the project root or environment variables are set.

### Issue: "Notification permission denied"

**Solution:** Users must manually grant notification permission in browser settings.

### Issue: "Device token not saved"

**Solution:** Check browser console for errors. Ensure VAPID key is correct.

### Issue: "firebase_uid column already exists"

**Solution:** The migration script handles this. The `device_tokens` table should still be created.

---

## API Endpoints

### Firebase Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/firebase/config` | GET | Get Firebase configuration |
| `/api/firebase/login` | POST | Login with Firebase ID token |
| `/api/firebase/register` | POST | Register with Firebase |
| `/api/firebase/register-doctor` | POST | Register doctor with Firebase |

### Cloud Messaging

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/device-token` | POST | Save device token |

---

## Firebase Features in MediCheck

### 1. Authentication
- Email/Password login
- Google OAuth login
- Role-based access (patient/doctor/admin)
- Custom claims for role management

### 2. Cloud Messaging
- Push notifications to users
- Push notifications to doctors
- Topic-based messaging (e.g., all doctors)
- Device token management

### 3. Notification Use Cases
- Notify user when doctor responds
- Notify doctors about new consultations
- Notify user when consultation is completed
- Notify doctor when user submits feedback

---

## Security Best Practices

1. **Never commit** `firebase-service-account.json` to version control
2. Use environment variables for sensitive data
3. Implement proper error handling
4. Validate Firebase tokens on the server
5. Use HTTPS in production
6. Regularly rotate API keys

---

## Next Steps

1. Set up Firebase project following this guide
2. Test authentication flow
3. Test notification system
4. Customize notification templates
5. Add more notification types as needed

---

## Support

For Firebase-specific issues, refer to:
- [Firebase Documentation](https://firebase.google.com/docs)
- [Firebase Support](https://firebase.google.com/support)

For app-specific issues, check the code comments and console logs.
