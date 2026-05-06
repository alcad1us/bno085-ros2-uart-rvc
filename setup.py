from setuptools import setup

package_name = 'bno085_uart'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/bno085.launch.py']),
    ],
    install_requires=['setuptools', 'pyserial'],
    zip_safe=True,
    maintainer='ozkan',
    maintainer_email='raclabrover@gmail.com',
    description='BNO085 IMU ROS2 driver via UART-RVC',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'bno085_node = bno085_uart.bno085_node:main',
        ],
    },
)
