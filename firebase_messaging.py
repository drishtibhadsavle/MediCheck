"""
Firebase Cloud Messaging Helper Module
Handles push notifications for users and doctors
"""

from firebase_admin import messaging
from firebase_config import initialize_firebase, is_firebase_enabled
import sqlite3

# Initialize Firebase
initialize_firebase()

def send_notification_to_user(user_id, title, body, data=None):
    """
    Send notification to a specific user
    
    Args:
        user_id: Local user ID
        title: Notification title
        body: Notification body
        data: Optional data dictionary
        
    Returns:
        dict: {'success': bool, 'message': str, 'sent_count': int}
    """
    if not is_firebase_enabled():
        return {
            'success': False,
            'message': 'Firebase is not enabled',
            'sent_count': 0
        }
    
    try:
        # Get user's device tokens
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        cursor.execute('SELECT token FROM device_tokens WHERE user_id = ?', (user_id,))
        tokens = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        if not tokens:
            return {
                'success': False,
                'message': 'No device tokens found for user',
                'sent_count': 0
            }
        
        # Send to all user's devices
        sent_count = 0
        failed_tokens = []
        
        for token in tokens:
            try:
                notification = messaging.Message(
                    notification=messaging.Notification(
                        title=title,
                        body=body
                    ),
                    data=data or {},
                    token=token
                )
                messaging.send(notification)
                sent_count += 1
            except messaging.UnregisteredIDError:
                # Token is invalid, remove it
                failed_tokens.append(token)
            except Exception as e:
                print(f"Error sending notification to token {token}: {e}")
                failed_tokens.append(token)
        
        # Remove failed tokens
        if failed_tokens:
            conn = sqlite3.connect('medical_app.db')
            cursor = conn.cursor()
            for token in failed_tokens:
                cursor.execute('DELETE FROM device_tokens WHERE token = ?', (token,))
            conn.commit()
            conn.close()
        
        return {
            'success': sent_count > 0,
            'message': f'Sent {sent_count} notification(s)',
            'sent_count': sent_count
        }
    except Exception as e:
        print(f"Error sending notification: {e}")
        return {
            'success': False,
            'message': str(e),
            'sent_count': 0
        }

def send_notification_to_doctors(title, body, data=None):
    """
    Send notification to all doctors
    
    Args:
        title: Notification title
        body: Notification body
        data: Optional data dictionary
        
    Returns:
        dict: {'success': bool, 'message': str, 'sent_count': int}
    """
    if not is_firebase_enabled():
        return {
            'success': False,
            'message': 'Firebase is not enabled',
            'sent_count': 0
        }
    
    try:
        # Get all doctors' device tokens
        conn = sqlite3.connect('medical_app.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT dt.token 
            FROM device_tokens dt
            JOIN users u ON dt.user_id = u.id
            WHERE u.user_type = 'doctor'
        ''')
        tokens = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        if not tokens:
            return {
                'success': False,
                'message': 'No device tokens found for doctors',
                'sent_count': 0
            }
        
        # Send via topic (more efficient)
        # First, send to topic
        try:
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                topic='doctors'
            )
            messaging.send(message)
            return {
                'success': True,
                'message': 'Notification sent to doctors topic',
                'sent_count': len(tokens)
            }
        except Exception as e:
            print(f"Error sending to topic: {e}")
            # Fallback: send to individual tokens
            sent_count = 0
            for token in tokens:
                try:
                    message = messaging.Message(
                        notification=messaging.Notification(
                            title=title,
                            body=body
                        ),
                        data=data or {},
                        token=token
                    )
                    messaging.send(message)
                    sent_count += 1
                except Exception as e2:
                    print(f"Error sending to token {token}: {e2}")
            
            return {
                'success': sent_count > 0,
                'message': f'Sent {sent_count} notification(s) to doctors',
                'sent_count': sent_count
            }
    except Exception as e:
        print(f"Error sending notification to doctors: {e}")
        return {
            'success': False,
            'message': str(e),
            'sent_count': 0
        }

def notify_user_doctor_response(user_id, doctor_name, message):
    """
    Notify user when doctor responds to their consultation
    
    Args:
        user_id: User ID to notify
        doctor_name: Name of the doctor who responded
        message: Response message
        
    Returns:
        dict: Notification result
    """
    return send_notification_to_user(
        user_id=user_id,
        title='Doctor Response Received',
        body=f'Dr. {doctor_name} has responded to your consultation: {message[:100]}...',
        data={
            'type': 'doctor_response',
            'action': 'view_consultation'
        }
    )

def notify_doctors_new_case(consultation_id, symptoms, patient_name):
    """
    Notify all doctors about a new consultation case
    
    Args:
        consultation_id: ID of the new consultation
        symptoms: Patient symptoms
        patient_name: Name of the patient
        
    Returns:
        dict: Notification result
    """
    return send_notification_to_doctors(
        title='New Consultation Assigned',
        body=f'New case from {patient_name}: {symptoms[:50]}...',
        data={
            'type': 'new_consultation',
            'consultation_id': str(consultation_id),
            'action': 'view_consultation'
        }
    )

def notify_user_consultation_completed(user_id, result_summary):
    """
    Notify user when their consultation is completed
    
    Args:
        user_id: User ID to notify
        result_summary: Summary of the consultation result
        
    Returns:
        dict: Notification result
    """
    return send_notification_to_user(
        user_id=user_id,
        title='Consultation Completed',
        body=f'Your consultation has been completed. {result_summary[:100]}...',
        data={
            'type': 'consultation_completed',
            'action': 'view_results'
        }
    )

def notify_doctor_feedback_submitted(doctor_id, consultation_id, patient_name):
    """
    Notify doctor when user submits feedback on their consultation
    
    Args:
        doctor_id: Doctor ID to notify
        consultation_id: ID of the consultation
        patient_name: Name of the patient
        
    Returns:
        dict: Notification result
    """
    return send_notification_to_user(
        user_id=doctor_id,
        title='New Feedback Received',
        body=f'Patient {patient_name} has submitted feedback on consultation #{consultation_id}',
        data={
            'type': 'new_feedback',
            'consultation_id': str(consultation_id),
            'action': 'view_feedback'
        }
    )

def send_multicast_notification(tokens, title, body, data=None):
    """
    Send multicast notification to multiple tokens
    
    Args:
        tokens: List of device tokens
        title: Notification title
        body: Notification body
        data: Optional data dictionary
        
    Returns:
        dict: {'success': bool, 'message': str, 'sent_count': int, 'failed_count': int}
    """
    if not is_firebase_enabled() or not tokens:
        return {
            'success': False,
            'message': 'Firebase not enabled or no tokens provided',
            'sent_count': 0,
            'failed_count': 0
        }
    
    try:
        # Send multicast message (max 500 tokens per request)
        batch_size = 500
        total_sent = 0
        total_failed = 0
        
        for i in range(0, len(tokens), batch_size):
            batch = tokens[i:i + batch_size]
            
            message = messaging.MulticastMessage(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                data=data or {},
                tokens=batch
            )
            
            response = messaging.send_multicast(message)
            total_sent += response.success_count
            total_failed += response.failure_count
        
        # Remove failed tokens from database
        if total_failed > 0:
            # Get failed tokens from response
            failed_tokens = []
            if hasattr(response, 'responses'):
                for idx, resp in enumerate(response.responses):
                    if not resp.success:
                        failed_tokens.append(tokens[idx])
            
            if failed_tokens:
                conn = sqlite3.connect('medical_app.db')
                cursor = conn.cursor()
                for token in failed_tokens:
                    cursor.execute('DELETE FROM device_tokens WHERE token = ?', (token,))
                conn.commit()
                conn.close()
        
        return {
            'success': total_sent > 0,
            'message': f'Sent {total_sent} notification(s), {total_failed} failed',
            'sent_count': total_sent,
            'failed_count': total_failed
        }
    except Exception as e:
        print(f"Error sending multicast notification: {e}")
        return {
            'success': False,
            'message': str(e),
            'sent_count': 0,
            'failed_count': 0
        }

def subscribe_to_topic(token, topic):
    """
    Subscribe a device token to a topic
    
    Args:
        token: Device token
        topic: Topic name
        
    Returns:
        bool: Success status
    """
    if not is_firebase_enabled():
        return False
    
    try:
        response = messaging.subscribe_to_topic([token], topic)
        return response.success_count > 0
    except Exception as e:
        print(f"Error subscribing to topic: {e}")
        return False

def unsubscribe_from_topic(token, topic):
    """
    Unsubscribe a device token from a topic
    
    Args:
        token: Device token
        topic: Topic name
        
    Returns:
        bool: Success status
    """
    if not is_firebase_enabled():
        return False
    
    try:
        response = messaging.unsubscribe_from_topic([token], topic)
        return response.success_count > 0
    except Exception as e:
        print(f"Error unsubscribing from topic: {e}")
        return False
