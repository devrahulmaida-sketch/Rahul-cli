from setuptools import setup, find_packages

setup(
    name="rahul-cli",
    version="2.0.0",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "rich>=13.7.0",
        "prompt_toolkit>=3.0.43",
        "click>=8.1.7",
        "groq>=0.9.0",
        "google-generativeai>=0.5.4",
        "openai>=1.30.0",
        "anthropic>=0.28.0",
        "httpx>=0.27.0",
        "requests>=2.31.0",
        "cryptography>=42.0.5",
        "python-dotenv>=1.0.1",
        "pydantic>=2.7.1",
    ],
    entry_points={
        "console_scripts": [
            "rahul=rahul:main",
            "Rahul=rahul:main",
        ],
    },
    author="devrahulmaida-sketch",
    description="Elite Bug Bounty Intelligence CLI Agent",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/devrahulmaida-sketch/Rahul-cli",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)