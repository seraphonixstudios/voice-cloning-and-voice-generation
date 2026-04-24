from setuptools import setup, find_packages
import os

def read_requirements():
    reqs = []
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    try:
        with open(os.path.join(base_dir, 'requirements.txt'), 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    reqs.append(line)
    except FileNotFoundError:
        reqs = [
            'pyqt6>=6.7.0',
            'numpy>=1.26.0',
            'scipy>=1.12.0',
            'soundfile>=0.12.1',
            'pydub>=0.25.1',
            'edge-tts>=6.1.12',
            'gtts>=2.5.1',
            'pillow>=10.2.0',
            'pyyaml>=6.0.1',
            'jinja2>=3.1.3',
            'mutagen>=2.1.1',
            'torch>=2.2.0',
            'torchvision>=0.17.0',
            'torchaudio>=2.2.0',
            'TTS>=0.22.0',
        ]
    
    return reqs

setup(
    name='voxforge-pro',
    version='1.0.0',
    description='Professional Voice Generation & Cloning System',
    author='VoxForge Team',
    packages=find_packages(),
    install_requires=read_requirements(),
    python_requires='>=3.10',
    entry_points={
        'console_scripts': [
            'voxforge=main:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Intended Audience :: End Users/Desktop',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Multimedia :: Sound/Audio :: Speech',
        'Topic :: Multimedia :: Sound/Audio :: Conversion',
    ],
)
