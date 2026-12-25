#!/bin/sh
# six stages of a snowfall seen from one spot
v="88,+1.65,40,-60,-4 weather=snow hour=11 fov=66"; ./verify/tour.sh shots/snowline.jpg 6 8 300 560 "$v sn=0" "$v sn=.15" "$v sn=.35" "$v sn=.55" "$v sn=.8" "$v sn=1"
