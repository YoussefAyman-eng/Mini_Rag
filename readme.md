#requirements


##install python using conda packages



##install the required packages

'''bash
$ pip install -r requirements.txt
'''



##setup the enviroment variables 

'''bash
$ cp .env.example .env
'''

setup your enviroment variables in .env like Open_ai_key

## run the fastapi server

'''bash
$ uvicorn main:app --reload --host 0.0.0.0 --port 5000
'''


## run these only on development

'''bash
$ sudo docker rm $(sudo docker ps -aq)
'''