pipeline {
  agent any
  options { disableConcurrentBuilds() }
  stages {
    stage('Construccion') {
      steps { sh 'docker build -t miapp:${BUILD_NUMBER} app' }
    }
    stage('Pruebas: SAST y dependencias') {
      steps {
        sh '''docker run --rm --volumes-from jenkins -w "$WORKSPACE" python:3.12-slim sh -c "pip install bandit pip-audit && mkdir -p reports && bandit -r app -f html -o reports/bandit.html; pip-audit -r app/requirements.txt > reports/pip-audit.txt || true"'''
        sh 'docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy image --severity HIGH,CRITICAL miapp:${BUILD_NUMBER}'
      }
    }
    stage('Despliegue') {
      steps { sh 'docker compose -p prod -f docker-compose.app.yml up -d --build' }
    }
    stage('DAST: OWASP ZAP') {
      steps {
        sh 'docker rm -f zap || true'
        sh 'docker run --user root --name zap --network devsecops -v /zap/wrk ghcr.io/zaproxy/zaproxy:stable zap-full-scan.py -t http://app:5000 -r zap.html -I || true'
        sh 'mkdir -p reports && docker cp zap:/zap/wrk/zap.html reports/'
      }
    }
  }
  post {
    always { archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: true }
  }
}
