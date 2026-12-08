"""Shared Sentinel-1 U-Net architecture and dB normalization."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


def conv(in_channels, channels):
    return nn.Sequential(
        nn.Conv2d(in_channels, channels, 3, padding=1), nn.ReLU(),
        nn.Conv2d(channels, channels, 3, padding=1), nn.ReLU(),
    )

class SmallUNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.first = conv(2, 8)
        self.second = conv(8, 16)
        self.middle = conv(16, 32)
        self.decode_second = conv(48, 16)
        self.decode_first = conv(24, 8)
        self.output = nn.Conv2d(8, 1, 1)

    def forward(self, x):
        first = self.first(x)
        second = self.second(F.max_pool2d(first, 2))
        middle = self.middle(F.max_pool2d(second, 2))
        second_up = self.decode_second(torch.cat(
            [F.interpolate(middle, size=second.shape[-2:], mode="nearest"), second], dim=1))
        first_up = self.decode_first(torch.cat(
            [F.interpolate(second_up, size=first.shape[-2:], mode="nearest"), first], dim=1))
        return self.output(first_up).squeeze(1)


def normalize_db(db):
    """Clip and scale VV/VH using the fixed training transform."""
    values = np.nan_to_num(db, nan=-35, posinf=5, neginf=-35)
    return (np.clip(values, -35, 5) + 15) / 20
