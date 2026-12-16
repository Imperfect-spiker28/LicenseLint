pipeline {
  agent any
  stages {
    stage('LicenseLint') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
