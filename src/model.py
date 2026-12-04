"""The lightweight feature-based attention SOC estimator.

Architecture copied from github.com/ahmedsalahacc/efficient-feature-attention-SoC-estimation
(Apache License 2.0), the code release of A. Abdulmaksoud and R. Ahmed, "Lightweight
Feature-Based Attention Network for Li-Ion Battery SOC Estimation", IEEE ITEC+EATS 2025.
Only the deterministic (uncertainty=False) path is kept; the configuration is the one
used in their notebook (5 inputs, 5 attention layers, hidden size 8, residual
attention), which has 1,713 trainable parameters.
"""
import torch
from torch import nn


class FeatureWiseAttention(nn.Module):
    def __init__(self, num_features, is_residual=False):
        super().__init__()
        self.attention = nn.Linear(num_features, num_features)
        self.is_residual = is_residual

    def forward(self, x):
        a = nn.functional.softmax(self.attention(x), dim=-1)
        return x * a + x if self.is_residual else x * a


class LinearResidualBlock(nn.Module):
    def __init__(self, input_size, output_size):
        super().__init__()
        self.model = nn.Sequential(
            nn.Linear(input_size, output_size),
            nn.ReLU(),
            nn.BatchNorm1d(output_size),
            nn.Linear(output_size, output_size),
        )
        self.input_mapping = nn.Linear(input_size, output_size)

    def forward(self, x):
        return self.model(x) + self.input_mapping(x)


class SoCEstimator(nn.Module):
    def __init__(self, input_size=5, num_layers=5, hidden_size=8, is_residual=True):
        super().__init__()
        layers = [LinearResidualBlock(input_size, hidden_size)]
        for _ in range(num_layers):
            layers.append(FeatureWiseAttention(hidden_size, is_residual=is_residual))
            layers.append(LinearResidualBlock(hidden_size, hidden_size))
        layers += [nn.Linear(hidden_size, 1), nn.Sigmoid()]
        self.model = nn.Sequential(*layers)
        for layer in self.model:
            if isinstance(layer, nn.Linear):
                nn.init.kaiming_normal_(layer.weight)
                nn.init.zeros_(layer.bias)

    def forward(self, x):
        return self.model(x).squeeze(-1)


def n_params(model) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
