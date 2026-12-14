"""Entrypoint: hand the rendered picture to the grader.

entry.png was rendered locally by render.py (Pillow is not guaranteed in
the grader sandbox, so this file uses only the standard library).
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs('/output', exist_ok=True)
    shutil.copyfile(os.path.join(here, 'entry.png'), '/output/entry.png')


if __name__ == '__main__':
    main()
