#!/bin/bash

chmod +x interface.py
export MODECOMP_PATH=$(pwd)
alias modecomp='$MODECOMP_PATH/interface.py'

echo "export MODECOMP_PATH=$(pwd)" >> ~/.bashrc
echo "alias modecomp='$MODECOMP_PATH/interface.py'" >> ~/.bashrc