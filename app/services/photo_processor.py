#!/usr/bin/env python3

"""Fotoğraf işleme servis katmanı"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple
import shutil
import uuid
import os
import tempfile

from biyoves import BiyoVes


PHOTO_TYPE_ALIASES = {
    "biometric": "biyometrik",
    "biyometrik": "biyometrik",
    "passport": "vesikalik",
    "vesikalik": "vesikalik",
    "us_visa": "abd_vizesi",
    "abd_vizesi": "abd_vizesi",
    "schengen_visa": "schengen",
    "schengen": "schengen",
}

LAYOUT_ALIASES = {
    "2li": "2li",
    "2lu": "2li",
    "2'li": "2li",
    "4lu": "4lu",
    "4lü": "4lu",
    "4'lü": "4lu",
}


class PhotoProcessingError(Exception):
    """Fotoğraf işleme hatası"""


@dataclass
class PhotoJob:
    input_path: Path
    photo_type: str
    layout_type: str
    output_path: Optional[Path] = None


@dataclass
class PhotoResult:
    job: PhotoJob
    output_path: Path


class PhotoProcessor:
    """BiyoVes tabanlı işleme servis katmanı"""

    def __init__(self, base_output_dir: Optional[Path] = None):
        default_dir = Path.home() / "BiyoVesOutputs"
        self.base_output_dir = Path(base_output_dir) if base_output_dir else default_dir
        self.base_output_dir.mkdir(parents=True, exist_ok=True)

    def _is_safe_path(self, path: Path) -> bool:
        """Checks if path is safe for legacy libraries (ASCII only)"""
        try:
            str(path).encode('ascii')
            return True
        except UnicodeEncodeError:
            return False

    def process_single(self, job: PhotoJob) -> PhotoResult:
        normalized_job = self._normalize_job(job)
        final_output_path = self._resolve_output_path(normalized_job)
        
        # Safe copy strategy for non-ASCII paths
        temp_input_path = None
        temp_output_path = None
        
        try:
            processing_input_path = normalized_job.input_path
            
            # If input path has special chars, copy to temp
            if not self._is_safe_path(normalized_job.input_path):
                temp_dir = Path(tempfile.gettempdir())
                temp_input_name = f"biyoves_in_{uuid.uuid4().hex}{normalized_job.input_path.suffix}"
                temp_input_path = temp_dir / temp_input_name
                shutil.copy2(normalized_job.input_path, temp_input_path)
                processing_input_path = temp_input_path
                
                # Also prepare a temp output path because the library might fail writing to non-ascii output too
                temp_output_name = f"biyoves_out_{uuid.uuid4().hex}.jpg"
                temp_output_path = temp_dir / temp_output_name
            
            # Use temp output if we are in safe mode, OR if the final output path itself is unsafe
            target_output_for_lib = final_output_path
            use_temp_output = temp_output_path is not None or not self._is_safe_path(final_output_path)
            
            if use_temp_output:
                if not temp_output_path:
                     temp_dir = Path(tempfile.gettempdir())
                     temp_output_name = f"biyoves_out_{uuid.uuid4().hex}.jpg"
                     temp_output_path = temp_dir / temp_output_name
                target_output_for_lib = temp_output_path

            processor = BiyoVes(str(processing_input_path), verbose=False)
            processor.create_image(
                normalized_job.photo_type,
                normalized_job.layout_type,
                str(target_output_for_lib)
            )
            
            # If we used a temp output, move it to final destination
            if use_temp_output and temp_output_path and temp_output_path.exists():
                # Ensure parent exists
                final_output_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(temp_output_path), str(final_output_path))
                
        except Exception as exc:
            raise PhotoProcessingError(str(exc)) from exc
        finally:
            # Cleanup temp input
            if temp_input_path and temp_input_path.exists():
                try:
                    os.remove(temp_input_path)
                except OSError:
                    pass
            # Cleanup temp output if it still exists (meaning move failed or something)
            if temp_output_path and temp_output_path.exists():
                 try:
                    os.remove(temp_output_path)
                 except OSError:
                    pass

        return PhotoResult(job=normalized_job, output_path=final_output_path)



    def _normalize_job(self, job: PhotoJob) -> PhotoJob:
        input_path = Path(job.input_path)
        if not input_path.exists():
            raise PhotoProcessingError(f"Dosya bulunamadı: {input_path}")

        photo_type = PHOTO_TYPE_ALIASES.get(job.photo_type.lower())
        if not photo_type:
            raise PhotoProcessingError(f"Geçersiz fotoğraf tipi: {job.photo_type}")

        layout_type = LAYOUT_ALIASES.get(job.layout_type.lower())
        if not layout_type:
            raise PhotoProcessingError(f"Geçersiz düzen tipi: {job.layout_type}")

        output_path = Path(job.output_path) if job.output_path else None
        return PhotoJob(
            input_path=input_path,
            photo_type=photo_type,
            layout_type=layout_type,
            output_path=output_path
        )

    def _resolve_output_path(self, job: PhotoJob) -> Path:
        if job.output_path:
            target = job.output_path
        else:
            target = self.base_output_dir / f"{job.input_path.stem}_{job.photo_type}_{job.layout_type}.jpg"

        target.parent.mkdir(parents=True, exist_ok=True)
        return self._make_unique(target)

    @staticmethod
    def _make_unique(path: Path) -> Path:
        if not path.exists():
            return path

        counter = 1
        stem = path.stem
        suffix = path.suffix or ".jpg"
        while True:
            candidate = path.with_name(f"{stem}_{counter}{suffix}")
            if not candidate.exists():
                return candidate
            counter += 1
