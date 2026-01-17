import sqlite3
import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import random

# Load the trained model
print("Loading trained model...")
model_data = joblib.load('enhanced_medical_model.pkl')
vectorizer = model_data['vectorizer']
classifier = model_data['classifier']
label_encoder = model_data['label_encoder']

print("Loading existing conditions and symptoms from database...")
conn = sqlite3.connect('medical_app.db')

# Get all conditions and their symptoms
query = '''
    SELECT c.name as condition, 
           GROUP_CONCAT(s.name, ' ') as symptoms
    FROM symptom_condition_mapping scm
    JOIN symptoms s ON scm.symptom_id = s.id
    JOIN conditions c ON scm.condition_id = c.id
    GROUP BY c.id
'''
df = pd.read_sql_query(query, conn)
conn.close()

print(f"Loaded {len(df)} conditions with symptoms")

# Create synthetic test data by varying symptoms
print("\nGenerating synthetic test data...")
synthetic_test_cases = []

# Symptom variations to simulate real-world scenarios
symptom_variations = {
    'fever': ['high temperature', 'elevated body temperature', 'feeling hot', 'body heat'],
    'headache': ['head pain', 'migraine', 'throbbing head', 'head hurts'],
    'cough': ['persistent cough', 'dry cough', 'wet cough', 'coughing'],
    'fatigue': ['tiredness', 'exhaustion', 'weakness', 'lack of energy'],
    'nausea': ['feeling sick', 'upset stomach', 'queasy', 'vomiting sensation'],
    'body ache': ['muscle pain', 'body pain', 'sore muscles', 'aching body'],
    'sore throat': ['throat pain', 'painful throat', 'scratchy throat', 'throat irritation'],
    'runny nose': ['nasal discharge', 'stuffy nose', 'congestion', 'nasal congestion'],
    'chills': ['shivering', 'feeling cold', 'cold sweats', 'shaking'],
    'sweating': ['excessive sweating', 'night sweats', 'perspiration', 'hot flashes'],
    'dizziness': ['lightheaded', 'vertigo', 'unsteady', 'fainting sensation'],
    'rash': ['skin rash', 'red spots', 'itchy skin', 'skin irritation'],
    'abdominal pain': ['stomach pain', 'belly ache', 'abdominal cramps', 'tummy pain'],
    'diarrhea': ['loose stools', 'frequent bowel movements', 'watery stool', 'stomach upset'],
    'vomiting': ['throwing up', 'emesis', 'nausea and vomiting', 'sick to stomach'],
    'yellow skin': ['jaundice', 'yellowing skin', 'yellow eyes', 'pale yellow complexion'],
    'dark urine': ['brown urine', 'dark colored urine', 'tea colored urine', 'amber urine'],
    'itching': ['pruritus', 'skin itching', 'scratchy skin', 'irritated skin'],
    'weight loss': ['losing weight', 'unintentional weight loss', 'weight reduction', 'slimming'],
    'increased thirst': ['excessive thirst', 'polydipsia', 'always thirsty', 'frequent drinking'],
    'frequent urination': ['polyuria', 'urinating often', 'frequent bathroom trips', 'excessive urination'],
    'blurred vision': ['vision problems', 'poor eyesight', 'fuzzy vision', 'unclear vision'],
    'slow healing': ['wounds not healing', 'poor wound healing', 'slow recovery', 'delayed healing'],
    'numbness': ['tingling', 'loss of sensation', 'pins and needles', 'reduced feeling'],
    'acne': ['pimples', 'breakouts', 'skin blemishes', 'facial spots'],
    'blackheads': ['clogged pores', 'dark spots', 'comedones', 'skin bumps'],
    'whiteheads': ['closed comedones', 'white bumps', 'skin cysts', 'pustules'],
    'oily skin': ['greasy skin', 'shiny face', 'excess oil', 'sebaceous skin']
}

# Generate multiple variations for each condition
num_variations_per_condition = 5

for idx, row in df.iterrows():
    original_symptoms = row['symptoms'].split()
    condition = row['condition']
    
    for variation_num in range(num_variations_per_condition):
        varied_symptoms = []
        
        for symptom in original_symptoms:
            # 70% chance to keep original symptom, 30% chance to use variation
            if symptom in symptom_variations and random.random() < 0.3:
                varied_symptom = random.choice(symptom_variations[symptom])
                varied_symptoms.append(varied_symptom)
            else:
                varied_symptoms.append(symptom)
        
        # Randomly add or remove some symptoms (10% chance)
        if random.random() < 0.1:
            # Add a random symptom from another condition
            all_symptoms = list(symptom_variations.keys())
            random_symptom = random.choice(all_symptoms)
            varied_symptoms.append(random_symptom)
        
        if random.random() < 0.1 and len(varied_symptoms) > 1:
            # Remove a random symptom
            varied_symptoms.pop(random.randint(0, len(varied_symptoms) - 1))
        
        synthetic_test_cases.append({
            'condition': condition,
            'symptoms': ' '.join(varied_symptoms),
            'variation': variation_num + 1
        })

print(f"Generated {len(synthetic_test_cases)} synthetic test cases")

# Create DataFrame from synthetic data
synthetic_df = pd.DataFrame(synthetic_test_cases)

# Prepare data for testing
X_test = vectorizer.transform(synthetic_df['symptoms'])
y_true = label_encoder.transform(synthetic_df['condition'])

# Make predictions
print("\nTesting model on synthetic data...")
y_pred = classifier.predict(X_test)

# Get prediction probabilities
y_proba = classifier.predict_proba(X_test)

# Calculate metrics
accuracy = accuracy_score(y_true, y_pred)
precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)

print("\n" + "="*60)
print("MODEL PERFORMANCE ON SYNTHETIC TEST DATA")
print("="*60)
print(f"Total Test Cases: {len(synthetic_df)}")
print(f"Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
print(f"Precision: {precision:.4f} ({precision*100:.2f}%)")
print(f"Recall (Sensitivity): {recall:.4f} ({recall*100:.2f}%)")
print(f"F1-Score:  {f1:.4f} ({f1*100:.2f}%)")
print("="*60)

# Get per-class metrics
print("\nPer-Class Performance:")
print("-"*60)
unique_classes = np.unique(np.concatenate([y_true, y_pred]))
class_names_in_test = label_encoder.inverse_transform(unique_classes)
class_report = classification_report(y_true, y_pred, labels=unique_classes, target_names=class_names_in_test, zero_division=0)
print(class_report)

# Analyze prediction confidence
confidences = np.max(y_proba, axis=1)
print(f"\nPrediction Confidence Statistics:")
print(f"Mean Confidence: {np.mean(confidences):.4f}")
print(f"Median Confidence: {np.median(confidences):.4f}")
print(f"Min Confidence: {np.min(confidences):.4f}")
print(f"Max Confidence: {np.max(confidences):.4f}")

# Count correct vs incorrect predictions
correct_predictions = (y_true == y_pred).sum()
incorrect_predictions = len(y_true) - correct_predictions

print(f"\nCorrect Predictions: {correct_predictions} ({correct_predictions/len(y_true)*100:.2f}%)")
print(f"Incorrect Predictions: {incorrect_predictions} ({incorrect_predictions/len(y_true)*100:.2f}%)")

# Show some examples of incorrect predictions
if incorrect_predictions > 0:
    print("\nExamples of Incorrect Predictions:")
    print("-"*60)
    incorrect_indices = np.where(y_true != y_pred)[0]
    for i in incorrect_indices[:5]:  # Show first 5 incorrect predictions
        true_condition = label_encoder.inverse_transform([y_true[i]])[0]
        pred_condition = label_encoder.inverse_transform([y_pred[i]])[0]
        symptoms = synthetic_df.iloc[i]['symptoms']
        confidence = confidences[i]
        print(f"Symptoms: {symptoms}")
        print(f"True: {true_condition} | Predicted: {pred_condition} | Confidence: {confidence:.4f}")
        print("-"*60)

# Create visualizations
fig, axes = plt.subplots(2, 2, figsize=(15, 12))
fig.suptitle('MediCheck Model Performance on Synthetic Test Data', fontsize=16, fontweight='bold')

# 1. Overall Metrics Bar Chart
metrics = ['Accuracy', 'Precision', 'Recall\n(Sensitivity)', 'F1-Score']
values = [accuracy, precision, recall, f1]
colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c']

bars = axes[0, 0].bar(metrics, values, color=colors, alpha=0.8)
axes[0, 0].set_title('Overall Model Performance Metrics', fontweight='bold')
axes[0, 0].set_ylabel('Score')
axes[0, 0].set_ylim(0, 1.1)
axes[0, 0].grid(axis='y', alpha=0.3)

for bar, value in zip(bars, values):
    height = bar.get_height()
    axes[0, 0].text(bar.get_x() + bar.get_width()/2., height,
                    f'{value:.3f}',
                    ha='center', va='bottom', fontweight='bold')

# 2. Confusion Matrix
cm = confusion_matrix(y_true, y_pred)
im = axes[0, 1].imshow(cm, interpolation='nearest', cmap='Blues')
axes[0, 1].figure.colorbar(im, ax=axes[0, 1])
axes[0, 1].set_title('Confusion Matrix', fontweight='bold')
axes[0, 1].set_xlabel('Predicted')
axes[0, 1].set_ylabel('Actual')
axes[0, 1].set_xticks(np.arange(len(unique_classes)))
axes[0, 1].set_yticks(np.arange(len(unique_classes)))
axes[0, 1].set_xticklabels(class_names_in_test, rotation=45, ha='right')
axes[0, 1].set_yticklabels(class_names_in_test, rotation=0)

thresh = cm.max() / 2.
for i in range(cm.shape[0]):
    for j in range(cm.shape[1]):
        axes[0, 1].text(j, i, format(cm[i, j], 'd'),
                        ha="center", va="center",
                        color="white" if cm[i, j] > thresh else "black")

# 3. Prediction Confidence Distribution
axes[1, 0].hist(confidences, bins=20, color='#667eea', alpha=0.7, edgecolor='black')
axes[1, 0].axvline(np.mean(confidences), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(confidences):.3f}')
axes[1, 0].set_title('Prediction Confidence Distribution', fontweight='bold')
axes[1, 0].set_xlabel('Confidence Score')
axes[1, 0].set_ylabel('Frequency')
axes[1, 0].legend()
axes[1, 0].grid(alpha=0.3)

# 4. Correct vs Incorrect Predictions
labels = ['Correct', 'Incorrect']
counts = [correct_predictions, incorrect_predictions]
colors_pie = ['#4CAF50', '#F44336']

axes[1, 1].pie(counts, labels=labels, colors=colors_pie, autopct='%1.1f%%', startangle=90)
axes[1, 1].set_title('Prediction Accuracy Breakdown', fontweight='bold')

plt.tight_layout()
plt.savefig('synthetic_test_results.png', dpi=300, bbox_inches='tight')
print("\nVisualization saved as 'synthetic_test_results.png'")

# Create a detailed analysis report
report = f"""
MediCheck Disease Prediction Model - Synthetic Test Results
{'='*70}

TEST CONFIGURATION:
- Total Test Cases: {len(synthetic_df)}
- Variations per Condition: {num_variations_per_condition}
- Symptom Variation Rate: 30%
- Random Symptom Addition/Removal: 10%

PERFORMANCE METRICS:
- Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)
- Precision: {precision:.4f} ({precision*100:.2f}%)
- Recall (Sensitivity): {recall:.4f} ({recall*100:.2f}%)
- F1-Score:  {f1:.4f} ({f1*100:.2f}%)

PREDICTION CONFIDENCE:
- Mean: {np.mean(confidences):.4f}
- Median: {np.median(confidences):.4f}
- Range: [{np.min(confidences):.4f}, {np.max(confidences):.4f}]

PREDICTION BREAKDOWN:
- Correct Predictions: {correct_predictions} ({correct_predictions/len(y_true)*100:.2f}%)
- Incorrect Predictions: {incorrect_predictions} ({incorrect_predictions/len(y_true)*100:.2f}%)

ANALYSIS:
{'='*70}
The model was tested on synthetic data with varied symptom descriptions
to simulate real-world scenarios where patients might describe symptoms
differently. This provides a more realistic assessment of the model's
generalization capability compared to testing on the original training data.

The results show {'STRONG' if accuracy > 0.8 else 'MODERATE' if accuracy > 0.6 else 'WEAK'} performance with {'HIGH' if np.mean(confidences) > 0.8 else 'MODERATE' if np.mean(confidences) > 0.6 else 'LOW'} confidence scores.

{'The model demonstrates good generalization to varied symptom descriptions.' if accuracy > 0.8 else 'The model shows moderate performance and may benefit from more training data.' if accuracy > 0.6 else 'The model struggles with symptom variations and needs improvement.'}

RECOMMENDATIONS:
{'='*70}
1. Collect more diverse training data with varied symptom descriptions
2. Implement data augmentation techniques
3. Consider using more advanced NLP techniques (e.g., word embeddings)
4. Add confidence thresholds for clinical decision support
5. Implement human-in-the-loop validation for low-confidence predictions
"""

with open('synthetic_test_report.txt', 'w') as f:
    f.write(report)

print("\n" + "="*60)
print("SYNTHETIC TEST COMPLETE")
print("="*60)
print("\nGenerated Files:")
print("1. synthetic_test_results.png - Visual performance analysis")
print("2. synthetic_test_report.txt - Detailed analysis report")
print("\nThis test provides a more realistic assessment of the model's")
print("performance on varied symptom descriptions.")
