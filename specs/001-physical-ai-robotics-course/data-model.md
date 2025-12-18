# Data Model: Physical AI & Humanoid Robotics Course

## Entity Definitions

### Course (Course)
**Description**: Represents a complete robotics course with multiple modules
**Fields**:
- id: UUID (primary key)
- title: String (e.g., "Physical AI & Humanoid Robotics")
- description: Text
- duration: Integer (in hours)
- difficulty_level: Enum (beginner, intermediate, advanced)
- created_at: DateTime
- updated_at: DateTime
- status: Enum (draft, published, archived)

**Relationships**:
- One-to-Many: Module (course.modules)
- One-to-Many: Enrollment (course.enrollments)
- One-to-Many: Progress (course.progress)

### Module (Module)
**Description**: A specific module within a course (ROS 2, Digital Twin, etc.)
**Fields**:
- id: UUID (primary key)
- course_id: UUID (foreign key to Course)
- title: String (e.g., "ROS 2 Nervous System")
- description: Text
- order: Integer (sequence in course)
- duration: Integer (in hours)
- prerequisites: Text (JSON array of module IDs)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Course (module.course)
- One-to-Many: Lesson (module.lessons)
- One-to-Many: SimulationConfig (module.simulation_configs)

### Lesson (Lesson)
**Description**: Individual lesson within a module
**Fields**:
- id: UUID (primary key)
- module_id: UUID (foreign key to Module)
- title: String
- content: Text (Markdown format)
- lesson_type: Enum (theory, practical, assignment, capstone)
- duration: Integer (in minutes)
- video_url: String (optional)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Module (lesson.module)
- One-to-Many: Activity (lesson.activities)
- One-to-Many: Assessment (lesson.assessments)

### Activity (Activity)
**Description**: Interactive activity that students perform
**Fields**:
- id: UUID (primary key)
- lesson_id: UUID (foreign key to Lesson)
- title: String
- description: Text
- activity_type: Enum (simulation, hardware, ai_model, code_exercise)
- instructions: Text (Markdown format)
- parameters: JSON (activity-specific configuration)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Lesson (activity.lesson)
- One-to-Many: Submission (activity.submissions)

### Assessment (Assessment)
**Description**: Evaluation criteria and questions for a lesson
**Fields**:
- id: UUID (primary key)
- lesson_id: UUID (foreign key to Lesson)
- title: String
- assessment_type: Enum (quiz, project, simulation_task, hardware_task)
- questions: JSON (array of questions with answers)
- passing_score: Integer (percentage)
- time_limit: Integer (in minutes, optional)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Lesson (assessment.lesson)
- One-to-Many: Grade (assessment.grades)

### Student (Student)
**Description**: Course participant
**Fields**:
- id: UUID (primary key)
- email: String (unique)
- first_name: String
- last_name: String
- student_id: String (institutional ID)
- enrollment_date: DateTime
- last_access: DateTime
- status: Enum (active, inactive, completed, dropped)
- preferences: JSON (user preferences)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- One-to-Many: Enrollment (student.enrollments)
- One-to-Many: Progress (student.progress)
- One-to-Many: Submission (student.submissions)
- One-to-Many: Grade (student.grades)

### Enrollment (Enrollment)
**Description**: Student enrollment in a course
**Fields**:
- id: UUID (primary key)
- student_id: UUID (foreign key to Student)
- course_id: UUID (foreign key to Course)
- enrollment_date: DateTime
- start_date: DateTime
- completion_date: DateTime (nullable)
- status: Enum (enrolled, in_progress, completed, dropped)
- progress_percentage: Float (0.0 to 100.0)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Student (enrollment.student)
- Many-to-One: Course (enrollment.course)
- One-to-Many: Progress (enrollment.progress)

### Progress (Progress)
**Description**: Student progress tracking for specific modules/lessons
**Fields**:
- id: UUID (primary key)
- enrollment_id: UUID (foreign key to Enrollment)
- module_id: UUID (foreign key to Module, nullable)
- lesson_id: UUID (foreign key to Lesson, nullable)
- activity_id: UUID (foreign key to Activity, nullable)
- progress_type: Enum (module, lesson, activity)
- status: Enum (not_started, in_progress, completed)
- completion_percentage: Float (0.0 to 100.0)
- time_spent: Integer (in seconds)
- last_access: DateTime
- metadata: JSON (activity-specific progress data)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Enrollment (progress.enrollment)
- Many-to-One: Module (progress.module, optional)
- Many-to-One: Lesson (progress.lesson, optional)
- Many-to-One: Activity (progress.activity, optional)

### Submission (Submission)
**Description**: Student submission for an activity
**Fields**:
- id: UUID (primary key)
- activity_id: UUID (foreign key to Activity)
- student_id: UUID (foreign key to Student)
- submission_type: Enum (code, file, simulation_result, hardware_data)
- content: Text or JSON (submission content)
- submitted_at: DateTime
- status: Enum (pending, graded, returned)
- feedback: Text (instructor feedback)
- grade_id: UUID (foreign key to Grade, nullable)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Activity (submission.activity)
- Many-to-One: Student (submission.student)
- Many-to-One: Grade (submission.grade, optional)

### Grade (Grade)
**Description**: Assessment grades for students
**Fields**:
- id: UUID (primary key)
- assessment_id: UUID (foreign key to Assessment)
- student_id: UUID (foreign key to Student)
- score: Float (0.0 to 100.0)
- max_score: Float (maximum possible score)
- feedback: Text (instructor feedback)
- graded_at: DateTime
- grader_id: UUID (foreign key to Instructor)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Assessment (grade.assessment)
- Many-to-One: Student (grade.student)
- Many-to-One: Instructor (grade.grader)

### Instructor (Instructor)
**Description**: Course instructor or administrator
**Fields**:
- id: UUID (primary key)
- email: String (unique)
- first_name: String
- last_name: String
- employee_id: String (institutional ID)
- department: String
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- One-to-Many: Grade (instructor.grades)

### RoboticsProject (RoboticsProject)
**Description**: Student robotics project combining physical and AI elements
**Fields**:
- id: UUID (primary key)
- student_id: UUID (foreign key to Student)
- title: String
- description: Text
- project_type: Enum (simulation, hardware, hybrid)
- status: Enum (draft, in_progress, submitted, graded)
- created_at: DateTime
- updated_at: DateTime
- config: JSON (project configuration)

**Relationships**:
- Many-to-One: Student (project.student)
- One-to-Many: ProjectSubmission (project.project_submissions)

### AIBrain (AIBrain)
**Description**: AI model configuration for robotics control
**Fields**:
- id: UUID (primary key)
- name: String
- model_type: Enum (whisper, llm, vla, custom)
- framework: Enum (pytorch, tensorflow, tensorflow_lite)
- model_path: String (path to model file)
- input_format: String (description of input format)
- output_format: String (description of output format)
- parameters: JSON (model-specific parameters)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- One-to-Many: RoboticsProject (ai_brain.robotics_projects)

### SimulationConfig (SimulationConfig)
**Description**: Configuration for robotics simulation environments
**Fields**:
- id: UUID (primary key)
- module_id: UUID (foreign key to Module)
- name: String
- environment_type: Enum (gazebo, unity, isaac_sim, custom)
- config_file_path: String
- robot_model: String (URDF or model reference)
- sensors_config: JSON (sensor configuration)
- physics_config: JSON (physics parameters)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Many-to-One: Module (simulation_config.module)

### HardwareProfile (HardwareProfile)
**Description**: Configuration for physical hardware components
**Fields**:
- id: UUID (primary key)
- name: String
- robot_type: Enum (unitree_go1, unitree_a1, hiwonder_r1, custom)
- connection_type: Enum (ros2, direct_serial, network)
- parameters: JSON (hardware-specific parameters)
- sensors: JSON (list of connected sensors)
- actuators: JSON (list of actuators)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- One-to-Many: RoboticsProject (hardware_profile.robotics_projects)

## Validation Rules

### Course Validation
- Title must be 3-100 characters
- Description must be provided
- Duration must be positive
- Status must be one of allowed values

### Module Validation
- Title must be 3-100 characters
- Order must be unique within course
- Duration must be positive
- Course_id must reference existing course

### Student Validation
- Email must be valid and unique
- First name and last name must be provided
- Student_id must be unique within institution

### Progress Validation
- Progress percentage must be between 0.0 and 100.0
- Status must be appropriate for progress type
- Enrollment_id must reference existing enrollment

### Grade Validation
- Score must be between 0.0 and 100.0
- Max_score must be positive
- Assessment_id and student_id must reference existing records

## State Transitions

### Enrollment States
```
enrolled → in_progress → completed
enrolled → in_progress → dropped
enrolled → dropped
```

### Progress States
```
not_started → in_progress → completed
```

### Submission States
```
pending → graded → returned
```

### Project States
```
draft → in_progress → submitted → graded
```

## Indexes

### Performance Indexes
- Course.status
- Student.email
- Enrollment.student_id + course_id (unique)
- Progress.enrollment_id + progress_type
- Grade.assessment_id + student_id
- Submission.activity_id + student_id

### Query Optimization Indexes
- Progress.last_access (for analytics)
- Submission.submitted_at (for grading queue)
- Course.created_at (for course discovery)