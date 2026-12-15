import cv2 #import cv  library to read videos
import numpy as np
from triangle import draw_roi_triangle



#To work with webcam use cv2.VideoCapture(0)
#To work with file use cv2.VideoCapture("filepath")
cap = cv2.VideoCapture('car/test_video(5).mp4')

#Create a function to concentrate on the lines and remove the remaining part eg: cars,sky,buildings
def Region_of_interest(edges):
    height = edges.shape[0] # height of the image
    width = edges.shape[1] # width of the image
    #Traiangle
    polygon=np.array([[(0,height),(3050,height),(2050,150)]])
    '''
    #polygon for masking(crop)
    polygon = np.array([[
        (0, 540),       # P1
        (182, 221),     # P2
        (787, 248),     # P3
        (960, 540)      # P4
    ]], np.int32)'''
    #car/test_video(5).mp4 points polygon = np.array([[(0, 2160),(1400, 900),(2500, 864),(3840, 2160)]], np.int32)
    #car/test_video(7).mp4 points polygon = np.array([[(0, 1080),(672, 648),(1248, 648),(1824, 1080)]], np.int32)
    #Creat black mask and draw white triangle
    mask = np.zeros_like(edges)
    

    cv2.fillPoly(mask,polygon,255) #fill triangle with white

    #Apply the mask
    masked_image=cv2.bitwise_and(edges,mask)

    return masked_image,polygon

#To visualize the Region of interest the model is working on use the below function
def draw_roi_polygon(frame,polygon):
    overplay = frame.copy() #copies the current frame
    cv2.fillPoly(overplay,polygon,color=(0,255,0))

    return cv2.addWeighted(overplay,0.3,frame,0.7,0)

#Create a function to detect lanes
def detect_lines(image):
    #HoughlinesP uses Hough Transforma(--read more)  to detect straight lines
    lines=cv2.HoughLinesP(
        image, #pass the binary image i.e the processedd edge detected image
        rho = 1, # Distance resolution (in pixels)(--read more)
        theta = np.pi/180, # angular resolution (in pixels)
        threshold = 150, #1)100 , 2)50 3)30 less threshold means more lines the values will be same so we might get unnessesary likes such as craks or splits
        minLineLength = 40, # 1)40 2) min length of the line should be 
        maxLineGap = 30 #1)5 2)50 3)20 4)30 max gap between the line segments
    )
    return lines

#create a function to draw lines to visualize them
def display_lines(frame,lines):
    line_img=np.zeros_like(frame)
    if lines is not None:
        for  x1,y1,x2,y2 in lines:
            cv2.line(line_img,(x1,y1),(x2,y2),(0,255,0),10)
    return line_img

#create a function that seperate the lines (left,right)
def average_slope_intercept(frame,lines):
    left_lines=[]
    right_lines=[]
    if lines is None:
        return None
    for line in lines:
        x1,y1,x2,y2=line.reshape(4)

        if x2-x1==0:
            slope = float('inf')
        else:
            slope = (y2-y1)/(x2-x1) #To seperate Left and Right Lines
        if slope == float('inf') or slope == float('-inf'):
            continue
        intercept = y1-slope*x1 #Line Equation To Calculate Points
        if slope<-0.5: #Left line
            left_lines.append((slope,intercept))
        if slope>0.5:#Right line
            right_lines.append((slope,intercept))
        
        left_avg = np.average(left_lines,axis=0) if left_lines else None
        right_avg = np.average(left_lines,axis=0) if right_lines else None

        height=frame.shape[0]#calculate the size of the line to draw the line Takes no.of rows as the shape
        y1=height#bottom
        y2=int(height*0.6)#60% in middle where road diapears

    def make_coords(slope_intercept): # create the co-ordinates
        try:
            slope,intercept=slope_intercept
            x1=int((y1-intercept)/slope)
            x2=int((y2-intercept)/slope)
            return np.array([x1,y1,x2,y2])
        except:
            return np.array([0,0,0,0])
        
    lines_to_draw = []
    if left_lines:
        left_avg = np.average(left_lines, axis=0)
        if len(left_avg) == 2 and not np.isnan(left_avg).any():
            lines_to_draw.append(make_coords(left_avg))

    if right_lines:
        right_avg = np.average(right_lines, axis=0)
        if len(right_avg) == 2 and not np.isnan(right_avg).any():
            lines_to_draw.append(make_coords(right_avg))

    
    return np.array(lines_to_draw)

#Create a function to read Edge in the frame
def canny_edge_detection(frame):
   #To Convert a frame from color to greyscale image helps to simplify detection 
    gray = cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    #To remove noice from frame that is converted into grescale image
    blur = cv2.GaussianBlur(gray,(5,5),0)     # GuassianBlur(input,(kernal size),standart deviation) 
    #use the noice removed image that is blur to find the edge
    #Find Edges using the cv2.canny(input,thrusholds) thrushold like th1 < x < th2
    edges=cv2.Canny(blur,50,150)

    kernel = np.ones((5,5),np.uint8)
    closed = cv2.morphologyEx(edges,cv2.MORPH_CLOSE,kernel)

    return edges

#To readd video frames
while cap.isOpened():
    #ret is true if a frame is read &frame has the current video frame
    ret,frame = cap.read()
    #resize the frame to process it
    #If video is over res is false as frame doesnot read any value so we exit the while function 
    if not ret:
        break
    edges = canny_edge_detection(frame)
    cv2.namedWindow("edge",cv2.WINDOW_NORMAL)
    cv2.imshow("edge",edges)
    #pass the edge to the roi-Region of interest to get the frame masked for better accuracy 
    roi,polygon= Region_of_interest(edges)
    #To activate the function
    lines=detect_lines(roi)
    #To Get Averaged values
    average_lines=average_slope_intercept(frame,lines)
    #To activate the function
    line_img=display_lines(frame,average_lines)
    roi_visual = draw_roi_polygon(frame,polygon)
    # To combine two images cv2.addweighted(first_img_path,first_img_weight,second_img_path,second_img_weight,how bright it should be) | here weight is how transparent it the img should be
    combined=cv2.addWeighted(frame,1,line_img,1,1)
    #To see the frames in the video cv2.imshow("lineDetection",frame)

    #To see the Lines in the frame    |   cv2.imshow("canny Edge Detection", edges)
    #To see the traingle in the frame that is considered as the roi    |    # draw_roi_triangle(frame)

    #To see the area of interest in the frame   |   cv2.imshow("Area of Interest",roi)
    #you can also resize the windoe size heres how for this to workk sou should first name the window
    # After line_img = display_lines(...)
    if average_lines is not None and len(average_lines) == 2:
        left_x = average_lines[0][0]
        right_x = average_lines[1][0]
        lane_center = (left_x + right_x) // 2
        frame_center = frame.shape[1] // 2
        threshold = 30

        if frame_center < lane_center - threshold:
            indicator_text = "Right Indicator ON"
        elif frame_center > lane_center + threshold:
            indicator_text = "Left Indicator ON"
        else:
            indicator_text = "Centered"

        cv2.putText(
            frame, 
            indicator_text, 
            (50, 100), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            1.5, 
            (0, 255, 255), 
            3
        )

    cv2.namedWindow("Lane Detection",cv2.WINDOW_NORMAL) #I dont know what that window_normal is passed may be we can you a splitwindow or there are other modes |now i learned that the WINDOW_NORMAL allows you to resize freely or with the help of resize function
    #cv2.resizeWindow("Lane Detection",960,540)
    side_by_side = np.hstack((frame,roi_visual,line_img,combined))
    cv2.imshow("Lane Detection",side_by_side)
    #cv2.imshow("Line Detection",combined)
    #To quite by pressing q 
    if cv2.waitKey(25) & 0xFF == ord('q'):
        break


cap.release()
cv2.destroyAllWindows()