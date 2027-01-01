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
  - name: kaniko
    image: gcr.io/kaniko-project/executor:debug
    command: ["/busybox/cat"]
    tty: true
    volumeMounts:
    - name: docker-config
      mountPath: /kaniko/.docker
  volumes:
  - name: docker-config
    secret:
      secretName: dockerhub-creds
      items:
      - key: .dockerconfigjson
        path: config.json
'''
    }
  }
  environment {
    DH_USER = 'yogesh7023'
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
    stage('Build and push api') {
      steps {
        container(name: 'kaniko', shell: '/busybox/sh') {
          sh """
            /kaniko/executor \
              --context ${WORKSPACE}/app/api \
              --dockerfile ${WORKSPACE}/app/api/Dockerfile \
              --destination docker.io/${DH_USER}/selfheal-api:${GIT_COMMIT.take(7)}
          """
        }
      }
    }
    stage('Build and push worker') {
      steps {
        container(name: 'kaniko', shell: '/busybox/sh') {
          sh """
            /kaniko/executor \
              --context ${WORKSPACE}/app/worker \
              --dockerfile ${WORKSPACE}/app/worker/Dockerfile \
              --destination docker.io/${DH_USER}/selfheal-worker:${GIT_COMMIT.take(7)}
          """
        }
      }
    }
  }
}