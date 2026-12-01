// Same pipeline as .github/workflows/ci.yml, for teams on Jenkins.
pipeline {
    agent { docker { image 'python:3.12' } }
    stages {
        stage('Install')        { steps { sh 'pip install -r requirements.txt' } }
        stage('Build & train')  { steps { sh 'python src/data.py && python src/model.py' } }
        stage('Tests')          { steps { sh 'pytest -v --junitxml=results.xml' } }
        stage('AI eval gate')   { steps { sh 'python eval/run_eval.py' } }
    }
    post {
        always {
            junit 'results.xml'
            archiveArtifacts artifacts: 'eval/results/*', allowEmptyArchive: true
        }
    }
}
