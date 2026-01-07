import tensorflow as tf
from tensorflow.keras import layers, models
import numpy as np

# 1. Create a dummy dataset (Replace with your actual images)
# In a real scenario, use: tf.keras.preprocessing.image_dataset_from_directory
def create_model():
    model = models.Sequential([
        layers.Conv2D(32, (3, 3), activation='relu', input_shape=(64, 64, 3)),
        layers.MaxPooling2D((2, 2)),
        layers.Flatten(),
        layers.Dense(64, activation='relu'),
        layers.Dense(4, activation='softmax') # 4 classes: Left, Right, Back, Exit
    ])
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

model = create_model()
model.save('symbol_model.h5')
print("Model saved as symbol_model.h5")
