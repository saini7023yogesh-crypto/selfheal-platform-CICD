pipeline {
  agent {
    kubernetes {
      yaml '''
apiVersion: v1
kind: Pod
spec:
  containers:
  - name: python
    image: python:3.13-slim
    command: ["sleep"]
    args: ["infinity"]
'''
    }
  }
  stages {
    stage('Test api') {
      steps {
        container('python') {
          dir('app/api') {
            sh 'pip install --no-cache-dir -r requirements.txt'
            sh 'pytest -v'
          }
        }
      }
    }
  }
}