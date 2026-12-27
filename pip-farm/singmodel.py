"""Turns the Kokoro speech model (Apache 2.0) into a singer: opens it up so that length, pitch and loudness of every sound can be set from outside."""
import onnx,os
from onnx import helper as H, TensorProto as T
P='dl/kokoro/kokoro-multi-lang-v1_0/model.onnx'; OUT='_tmp/sing.onnx'
def build():
    m=onnx.load(P); g=m.graph; prod={o:n for n in g.node for o in n.output}
    f0=[n for n in g.node if n.name=='/decoder/Unsqueeze'][0].input[0]; en=[n for n in g.node if n.name=='/decoder/Unsqueeze_1'][0].input[0]; du='/Clip_output_0'
    use={f0:'use_f0',en:'use_n',du:'use_d'}; new=[]
    # every value can be replaced: out = where(use, own, predicted)
    ren={f0:'f0_mix',en:'n_mix',du:'d_mix'}; own={f0:'f0_in',en:'n_in',du:'d_in'}
    for n in g.node:
        for i,x in enumerate(n.input):
            if x in ren: n.input[i]=ren[x]
    pos={x:list(g.node).index(prod[x]) for x in ren}
    for x in sorted(ren,key=lambda x:-pos[x]):
        g.node.insert(pos[x]+1,H.make_node('Where',[use[x],own[x],x],[ren[x]],name='mix_'+ren[x]))
    for x in ren: g.input.extend([H.make_tensor_value_info(use[x],T.BOOL,[1]),H.make_tensor_value_info(own[x],T.FLOAT,[1,None])])
    for x,nm in((f0,'f0_out'),(en,'n_out'),(du,'d_out')): g.node.append(H.make_node('Identity',[x],[nm])); g.output.append(H.make_tensor_value_info(nm,T.FLOAT,None))
    onnx.save(m,OUT); print('saved',f0,en,du)
if __name__=='__main__': build()
