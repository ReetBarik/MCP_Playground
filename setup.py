from setuptools import setup, find_packages

setup(
    name="chatbot-mcp",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "mcp>=1.0.0",
        "fastmcp>=0.1.0",
    ],
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "chatbot-mcp=chatbot_mcp.server:main",
        ],
    },
)
