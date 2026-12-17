import cv2, json
W='/tmp/claude-0/s/569417008534/scratchpad/work/'
det=cv2.FaceDetectorYN.create('/tmp/claude-0/s/569417008534/scratchpad/models/face_detection_yunet_2023mar.onnx','',(1280,720),score_threshold=0.5,nms_threshold=0.3,top_k=50)
cap=cv2.VideoCapture(W+'inter.mp4'); res=[]
while True:
    ok,f=cap.read()
    if not ok: break
    _,faces=det.detect(cv2.convertScaleAbs(f,alpha=1.6,beta=10)); L=[]
    if faces is not None:
        for x,y,w,h,*r in faces: L.append([round(float(x+w/2),1),round(float(y+h/2),1),round(float(w),1),round(float(r[-1]),2)])
    res.append(L)
json.dump(res,open(W+'faces.json','w')); print('frames',len(res))
