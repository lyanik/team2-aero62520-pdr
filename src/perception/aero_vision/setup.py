"""Install the block detector, launch files and RViz configuration."""

from glob import glob

from setuptools import find_packages, setup

package_name = 'aero_vision'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/config', glob('config/*')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Leyla Yanik',
    maintainer_email='leyla.s.yanik@gmail.com',
    description='Perception for Team 2: detects coloured objects in RealSense RGB-D images.',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': ['vision_node = aero_vision.vision_node:main'],
    },
)
