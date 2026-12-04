import sys;sys.path.insert(0,'/home/user/video-processor/kitob/r4/h5')
import q_lib,importlib
for m in sys.argv[1:]: importlib.import_module(m)
q_lib.save('/home/user/video-processor/kitob/r4/h5/qosh.pdf')
d=q_lib.doc
import fitz
for i in range(len(d)): d[i].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save('/tmp/claude-0/-home-user-video-processor/e38f87eb-8760-5547-8662-11b395051bca/scratchpad/q%d.png'%i)
print(len(d))
