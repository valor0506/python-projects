
import os
import numpy as np
from skimage.io import imread
from skimage.transform import resize
from skimage.feature import hog
from sklearn.metrics import classification_report
import joblib

cheating_dir = 'cheating_detection_project/dataset/cheating'
not_cheating_dir = 'cheating_detection_project/dataset/not_cheating'

data = []
labels = []

for label, folder in enumerate([not_cheating_dir, cheating_dir]):
    for file in os.listdir(folder):
        img_path = os.path.join(folder, file)
        image = imread(img_path, as_gray=True)
        image_resized = resize(image, (128, 64))
        features, _ = hog(image_resized, pixels_per_cell=(8, 8), cells_per_block=(2, 2), visualize=True)
        data.append(features)
        labels.append(label)

clf = joblib.load('cheating_detection_project/model.joblib')
predictions = clf.predict(data)

print(classification_report(labels, predictions, target_names=['Not Cheating', 'Cheating']))
