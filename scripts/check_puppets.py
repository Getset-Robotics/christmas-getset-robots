"""FK(q=0) must reproduce each asset's authored link poses."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pxr import Usd
from puppet import Puppet
for a in sys.argv[1:]:
    p = Puppet(Usd.Stage.CreateInMemory(), "/X", a, {"Physics": "PhysX"})
    print(Path(a).name, "roots", p.roots, "dofs", p.dof_names, "links", len(p.bodies), "zero-pose err %.2e m" % p.check_zero_pose())
