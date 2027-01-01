#pragma once

/* Picks the pin map. Default: the DevKitC breadboard.
 * Rev A production board: idf.py -B build-reva -D TINYDAP_BOARD=reva build */
#ifdef TINYDAP_BOARD_REVA
#include "board_reva.h"
#else
#include "board_devkitc.h"
#endif
