from setuptools import setup
import os
from glob import glob

package_name = 'symbol_maze_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/models', glob('models/*.h5')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='moaaz',
    maintainer_email='moaaz@email.com',
    description='CNN-based TurtleBot3 maze navigation',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'cnn_node = symbol_maze_robot.cnn_node:main',
            'control_node = symbol_maze_robot.control_node:main',
        ],
    },
)

