// Playgama's 1080x1920 portrait: the 2:3 portrait scene at 9:16, with the vertical field of view opened from 60 to
// 69 degrees so the horizontal one stays the same and the whole cast still fits across the frame.
window.__CFG = { cam:[6, 0.8, -149.2], look:[6, 5.0, -110], fov:69, cast:[ ['makeColossus', 6, -131, 3.1], ['makeMummy', 7.25, -143.5, 1.0], ['makeJackal', 4.75, -143.3, 1.0], ['makeJaguarKnight', 8.7, -140.6, 1.0], ['makeMinotaur', 3.2, -140.4, 1.0, true] ], tweak(){ window.__LOOK({center:[6,-138], sunOff:[-22, 16, -34]}); }, };
