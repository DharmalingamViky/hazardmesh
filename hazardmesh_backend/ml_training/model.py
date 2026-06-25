"""ILSTM + 1D-LBP pothole classifier model definition.

Shared between training (notebook) and inference (inference.py).
"""

import torch.nn as nn


class ILSTMPotholeClassifier(nn.Module):
    """ILSTM + 1D-LBP pothole classifier — 1:1 PyTorch port of the Keras original.

    Architecture:
        LSTM(128, return_sequences) → Dropout(0.3)
        LSTM(64, return_sequences)  → Dropout(0.3)
        LSTM(32)                    → Dropout(0.3)
        Linear(64, ReLU)           → Dropout(0.2)   [lbp_features]
        Linear(32, ReLU)           → Dropout(0.2)   [histogram_features]
        Linear(16, ReLU)           → Dropout(0.2)   [fully_connected]
        Linear(2)                                    [classification]
    """

    def __init__(self, n_features, n_classes=2, class_weights=None):
        super().__init__()
        self.lstm1 = nn.LSTM(n_features, 128, batch_first=True)
        self.drop1 = nn.Dropout(0.3)
        self.lstm2 = nn.LSTM(128, 64, batch_first=True)
        self.drop2 = nn.Dropout(0.3)
        self.lstm3 = nn.LSTM(64, 32, batch_first=True)
        self.drop3 = nn.Dropout(0.3)
        self.head = nn.Sequential(
            nn.Linear(32, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(16, n_classes),
        )
        self.class_weights = class_weights

    def forward(self, input_values, labels=None, **kwargs):
        x, _ = self.lstm1(input_values)
        x = self.drop1(x)
        x, _ = self.lstm2(x)
        x = self.drop2(x)
        x, _ = self.lstm3(x)
        x = self.drop3(x[:, -1, :])  # last timestep only
        logits = self.head(x)
        loss = None
        if labels is not None:
            weight = (
                self.class_weights.to(logits.device)
                if self.class_weights is not None
                else None
            )
            loss = nn.CrossEntropyLoss(weight=weight)(logits, labels)
        return {"loss": loss, "logits": logits}
