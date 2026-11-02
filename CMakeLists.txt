cmake_minimum_required(VERSION 3.20)
project(behavioral_flash_crash_simulator CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
add_compile_options(-Wall -Wextra)

add_executable(sim src/main.cpp)
add_executable(tests tests/tests.cpp)

enable_testing()
add_test(NAME tests COMMAND tests)
