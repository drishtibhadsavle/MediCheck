// Firebase Cloud Messaging Service Worker
importScripts('https://www.gstatic.com/firebasejs/10.7.1/firebase-app-compat.js');
importScripts('https://www.gstatic.com/firebasejs/10.7.1/firebase-messaging-compat.js');

// Initialize Firebase in the service worker
firebase.initializeApp({
    apiKey: "AIzaSyCJ8_HBM3bTlKQDBIhf1DmB7NKaUkBrMWg",
    authDomain: "medicheck-57695.firebaseapp.com",
    projectId: "medicheck-57695",
    storageBucket: "medicheck-57695.firebasestorage.app",
    messagingSenderId: "709169735928",
    appId: "1:709169735928:web:1dd415af189c3cfd9d330d",
    measurementId: "G-X1JT0K23VB"
});

// Retrieve an instance of Firebase Messaging so that it can handle background messages
const messaging = firebase.messaging();

// Handle background messages
messaging.onBackgroundMessage((payload) => {
    console.log('[firebase-messaging-sw.js] Received background message ', payload);
    
    // Customize notification here
    const notificationTitle = payload.notification.title;
    const notificationOptions = {
        body: payload.notification.body,
        icon: payload.notification.icon || '/static/icon.png',
        badge: payload.notification.badge || '/static/badge.png',
        data: payload.data,
        click_action: payload.notification.click_action || '/'
    };
    
    self.registration.showNotification(notificationTitle, notificationOptions);
});

// Handle notification click
self.addEventListener('notificationclick', (event) => {
    console.log('[firebase-messaging-sw.js] Notification click received', event);
    
    event.notification.close();
    
    // Get the data from the notification
    const data = event.notification.data || {};
    const actionUrl = data.action || '/';
    
    // Open the app with the appropriate URL
    event.waitUntil(
        clients.matchAll({ type: 'window', includeUncontrolled: true })
            .then((clientList) => {
                // If a window is already open, focus it
                for (const client of clientList) {
                    if (client.url === actionUrl && 'focus' in client) {
                        return client.focus();
                    }
                }
                // Otherwise, open a new window
                if (clients.openWindow) {
                    return clients.openWindow(actionUrl);
                }
            })
    );
});
