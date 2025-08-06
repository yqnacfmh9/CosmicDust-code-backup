map=[["a","0","c","d","e"],
     ["f","0","g","j","0"],
     ["l","0","0","o","p"],
     ["q","r","s","0","u"],
     ["0","0","x","y","z"]]
 

#通過給予的字母獲得起所選定字母的位置
def GetPosition(a):
    for i in range(len(map)):
        for j in range(len(map[i])):
            if(map[i][j]==a):
                return(i,j)
 

#獲得字母相鄰的四個子位置
def GetChild(position):
    ls=[("-1","0"),("0","+1"),("+1","0"),("0","-1")]
    child=[]
    for i in range(4):
        try:
            Hang=position[0]+eval(ls[i][0])
            Lie=position[1]+eval(ls[i][1])
            if(Hang>=0 and Lie>=0 ):
                if(map[Hang][Lie]!="0"):
                    child.append(map[Hang][Lie])
        except:
            pass
    return child
 

#通過不斷尋找子位置當找到選定的地點後，通過逆推找到最佳路線
def FindWay(starts,end,map):
    start=list(starts)
    cacheLs=[]
    way=[]
    d={}
    flag=True
    while flag:
        for i in start:
            cacheLs.append(i)
        ls=[]
        for i in start:
            if i==end:
                way.append(i)
                while True:
                    way.append(d[i])
                    i=d[i]
                    if i==starts:
                        break
                flag=False
        for i in start:
            child=GetChild(GetPosition(i))
            for j in child:
                if j not in cacheLs and j not in ls:
                    ls.append(j)
                    d[j]=i
        start=ls
    return way[::-1]


#輸出尋路結果
way=FindWay("g","a",map)
for i in way:
    if i==way[-1]:
        print(i)
    else:
        print(i,end="=>")