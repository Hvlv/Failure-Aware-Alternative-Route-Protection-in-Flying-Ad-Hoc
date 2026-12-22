import cppyy
cppyy.cppdef('''
#include <sstream>
#include <string>
static std::ostringstream g_l;
static int g_c=0;
void T_add(){ g_l << "x,"; g_c++; }
std::string T_dump(){ return g_l.str(); }
int T_cnt(){ return g_c; }
''')
g=cppyy.gbl
g.T_add(); g.T_add()
print(repr(str(g.T_dump())), g.T_cnt())
