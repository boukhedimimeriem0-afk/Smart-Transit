
pipeline {
    agent any

    environment {
        DOCKERHUB_USER = 'meriemboukhedimi172'
        BOOKING_IMAGE = 'smart-transit-booking'
        VALIDATION_IMAGE = 'smart-transit-validation'
    }

    stages {
        stage('Test Booking') {
            steps {
                sh '''
                    docker run --rm \
                      -v "$WORKSPACE/booking-service:/app" \
                      -w /app \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir -r requirements.txt && pytest -v"
                '''
            }
        }

        stage('Test Validation') {
            steps {
                sh '''
                    docker run --rm \
                      -v "$WORKSPACE/validation-service:/app" \
                      -w /app \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir -r requirements.txt && pytest -v"
                '''
            }
        }

        stage('Prepare Image Tag') {
            steps {
                script {
                    env.IMAGE_TAG = sh(
                        script: 'git rev-parse --short HEAD',
                        returnStdout: true
                    ).trim()
                }
                echo "Docker image tag: ${IMAGE_TAG}"
            }
        }

        stage('Build Images') {
            steps {
                sh '''
                    docker build -t "$DOCKERHUB_USER/$BOOKING_IMAGE:$IMAGE_TAG" ./booking-service
                    docker build -t "$DOCKERHUB_USER/$VALIDATION_IMAGE:$IMAGE_TAG" ./validation-service
                '''
            }
        }

        stage('Push Images') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_TOKEN'
                )]) {
                    sh '''
                        set +x
                        echo "$DOCKER_TOKEN" | docker login \
                          --username "$DOCKER_USER" \
                          --password-stdin

                        docker push "$DOCKERHUB_USER/$BOOKING_IMAGE:$IMAGE_TAG"
                        docker push "$DOCKERHUB_USER/$VALIDATION_IMAGE:$IMAGE_TAG"

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([file(
                    credentialsId: 'kubeconfig',
                    variable: 'KUBECONFIG'
                )]) {
                    sh './k8s/deploy.sh'
                }
            }
        }
    }

    post {
        always {
            echo 'Smart Transit CI/CD pipeline finished.'
        }
    }
}
