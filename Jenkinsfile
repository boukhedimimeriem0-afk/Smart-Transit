pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out Smart-Transit project'
            }
        }

        stage('Build') {
            steps {
                echo 'Preparing Booking Service'
                echo 'Preparing Validation Service'
            }
        }

        stage('Test') {
            steps {
                echo 'Running Smart-Transit tests'
            }
        }
    }
}
