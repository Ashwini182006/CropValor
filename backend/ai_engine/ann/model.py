"""
CropValor - ANN Model Architecture V3

Moderate-size neural network for tabular agricultural
residue classification.

Architecture:
Input
  ↓
Dense 128
  ↓
Batch Normalization
  ↓
Dropout
  ↓
Dense 64
  ↓
Batch Normalization
  ↓
Dropout
  ↓
Dense 32
  ↓
Output Softmax
"""

from tensorflow.keras.models import Sequential

from tensorflow.keras.layers import (
    Input,
    Dense,
    Dropout,
    BatchNormalization
)

from tensorflow.keras.regularizers import l2

from tensorflow.keras.optimizers import Adam


def create_ann_model(
    input_size,
    output_size
):

    model = Sequential([

        Input(
            shape=(input_size,)
        ),

        Dense(
            128,
            activation="relu",
            kernel_regularizer=l2(0.0005)
        ),

        BatchNormalization(),

        Dropout(0.20),


        Dense(
            64,
            activation="relu",
            kernel_regularizer=l2(0.0005)
        ),

        BatchNormalization(),

        Dropout(0.15),


        Dense(
            32,
            activation="relu",
            kernel_regularizer=l2(0.0005)
        ),


        Dense(
            output_size,
            activation="softmax"
        )
    ])


    model.compile(

        optimizer=Adam(
            learning_rate=0.001
        ),

        loss="sparse_categorical_crossentropy",

        metrics=[
            "accuracy"
        ]
    )


    return model