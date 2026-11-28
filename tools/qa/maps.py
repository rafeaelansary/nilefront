"""Every map the scanners visit, and the game call that takes you there (enemies are cleared afterwards)."""
MAPS = [('giza', "chatRun('/tp 1')"), ('nile', "enterNileWave()"), ('tomb', "restartStage('boss', 1)"),
        ('greece', "chatRun('/tp 3')"), ('hydra', "enterHydraArena()"), ('rome', "chatRun('/tp 5')"),
        ('colosseum', "enterColosseumArena()"), ('cairo', "chatRun('/tp 7')"), ('ifrit', "enterIfritArena()"),
        ('laventa', "chatRun('/tp mexico 1 1')"), ('tenochtitlan', "chatRun('/tp mexico 2 1')"), ('aztecmarket', "enterAztecMarketHub('')"),
        ('birka', "chatRun('/tp sweden 1 1')"), ('fjord', "chatRun('/tp sweden 2 1')"), ('ladoga', "enterLadogaMarketHub('')"),
        ('xiangyang', "chatRun('/tp china 1 1')"), ('linan', "chatRun('/tp china 2 1')"), ('ages', "enterFinalArena('')"),
        ('nilebank', "enterNileBankHub('')")]
