import tests.test_packet as m, inspect
fns=[v for k,v in vars(m).items() if k.startswith("test_")]
for f in fns: f(); print("PASS",f.__name__)
print(f"{len(fns)} passed")
