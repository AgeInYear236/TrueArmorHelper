# True Armor Helper

A tool for splitting a 128x80 sprite sheet into three parts according to a specific template.


## Description

This program extracts specific zones from a source sprite sheet (128x80) and generates:

- **Head** (40x1120) - vertical strip with head animations
- **Legs** (40x1120) - vertical strip with boots and movement
- **Body** (360x224) - composite image with all body parts
- **Bodyparts** folder - individual scaled body parts for manual placement

The tool features a simple GUI interface that automates the entire splitting process.

## Installation

### Prerequisites
- Python 3.6 or higher
- pip (Python package installer)

### Steps

1. Clone the repository:
```bash
git clone https://github.com/AgeInYear236/TrueArmorHelper.git
```