from setuptools import setup
from glob import glob
import os

package_name = 'cr5_dg4f_cell'


setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*.launch.py'))),
        (os.path.join('share', package_name, 'urdf'), glob(os.path.join('urdf', '*'))),
        (os.path.join('share', package_name, 'config'), glob(os.path.join('config', '*'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='tech_ozeki',
    maintainer_email='tech.ozeki@example.com',
    description='CR5/nova2/nova5 with DG4F and DG3F-M integration utilities',
    license='BSD-3-Clause',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'continuous_cell = cr5_dg4f_cell.continuous_cell:main',
            'continuous_cell_dg3f_m = cr5_dg4f_cell.continuous_cell_dg3f_m:main',
            'robot_description_topic = cr5_dg4f_cell.robot_description_topic:main',
            'joint_state_relay = cr5_dg4f_cell.joint_state_relay:main',
        ],
    },
)
