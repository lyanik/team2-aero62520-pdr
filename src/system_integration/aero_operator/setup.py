"""Install the safety supervisor, operator panel, launch files and config."""

from glob import glob

from setuptools import find_packages, setup

package_name = 'aero_operator'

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
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Leyla Yanik',
    maintainer_email='leyla.s.yanik@gmail.com',
    description='Team 2 e-stop chain: safety supervisor (NUC) and operator panel (laptop).',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'safety_supervisor = aero_operator.safety_supervisor:main',
            'operator_panel = aero_operator.operator_panel:main',
        ],
    },
)
