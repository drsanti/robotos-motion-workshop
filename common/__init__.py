"""Shared cross-platform SDK, DSP utilities, and models for RobotOS Motion Workshop."""

from .board_client import Ws28pBoardClient
from .dsp import PidController, compute_fft_spectrum, compute_rms, compute_tilt_deg
from .models import ArmJoints, ButtonEvent, DronePose, ImuSample, SafetyLimits
from .sim_client import StudioSimClient

__all__ = [
    "ArmJoints",
    "ButtonEvent",
    "DronePose",
    "ImuSample",
    "PidController",
    "SafetyLimits",
    "StudioSimClient",
    "Ws28pBoardClient",
    "compute_fft_spectrum",
    "compute_rms",
    "compute_tilt_deg",
]
