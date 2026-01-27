#!/bin/bash

# Ensure DPMS is enabled
xset +dpms
(sleep 0.05 && xset dpms force off) &
