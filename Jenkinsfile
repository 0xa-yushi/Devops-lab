// Phase 2 + 9 + 11: CI pipeline. Triggered on every GitHub push via webhook.
pipeline {
  agent any
  triggers { githubPush() }
  options { timestamps(); buildDiscarder(logRotator(numToKeepStr: '15')) }
  environment {
    IMAGE      = "YOUR_DOCKERHUB_USER/taskmanager"
    TAG        = "${env.BUILD_NUMBER}"
    // Secrets live in Jenkins Credentials store - never in the repo
    DOCKER_CRED = credentials('dockerhub-creds')      // username/password
    SONAR_TOKEN = credentials('sonar-token')          // secret text
    GIT_CRED    = 'github-creds'
  }
  stages {
    stage('Checkout') { steps { checkout scm } }

    stage('Build & Unit Test') {
      steps {
        dir('app') {
          sh '''
            python3 -m venv .venv && . .venv/bin/activate
            pip install -q -r requirements.txt
            pytest --cov=app --cov-report=xml --junitxml=report.xml
          '''
        }
      }
      post { always { junit 'app/report.xml' } }
    }

    stage('SonarQube Analysis') {
      steps {
        withSonarQubeEnv('sonarqube') {
          sh 'sonar-scanner -Dsonar.login=$SONAR_TOKEN'
        }
      }
    }
    stage('Quality Gate') {
      steps { timeout(time: 5, unit: 'MINUTES') { waitForQualityGate abortPipeline: true } }
    }

    stage('Package (Docker build)') {
      steps { sh 'docker build -t $IMAGE:$TAG -t $IMAGE:latest app/' }
    }

    stage('Image Scan (Trivy)') {
      steps { sh 'trivy image --exit-code 1 --severity CRITICAL --ignore-unfixed $IMAGE:$TAG' }
    }

    stage('Push Image') {
      steps {
        sh '''
          echo $DOCKER_CRED_PSW | docker login -u $DOCKER_CRED_USR --password-stdin
          docker push $IMAGE:$TAG && docker push $IMAGE:latest
        '''
      }
    }

    // GitOps: CI only updates the manifest in Git; ArgoCD does the deploy.
    stage('Update GitOps Manifest') {
      when { branch 'main' }
      steps {
        withCredentials([usernamePassword(credentialsId: env.GIT_CRED, usernameVariable: 'GU', passwordVariable: 'GP')]) {
          sh '''
            sed -i "s|image: .*taskmanager:.*|image: $IMAGE:$TAG|" k8s/deployment.yaml
            git config user.email "jenkins@ci" && git config user.name "jenkins"
            git commit -am "ci: deploy image $TAG [skip ci]" || true
            git push https://$GU:$GP@github.com/YOUR_GITHUB_USER/task-manager-devops.git HEAD:main
          '''
        }
      }
    }
  }
  post {
    success { echo "Build ${TAG} succeeded" }
    failure { echo "Build ${TAG} failed" /* add: slackSend / mail for bonus marks */ }
    always  { sh 'docker logout || true' }
  }
}
