import asyncio

async def func1():
  print('第一個')
  await asyncio.sleep(1)
  print('第一個-2')
  

async def func2():
  print('第二個')
  await asyncio.sleep(1)
  print('第二個-2')
  

async def func3():
  print('第三個')
  await asyncio.sleep(1)
  print('第三個-2')


  
if __name__ == '__main__':
  tasks =[func1(),func2(),func3()]
  asyncio.run(asyncio.wait(tasks))
