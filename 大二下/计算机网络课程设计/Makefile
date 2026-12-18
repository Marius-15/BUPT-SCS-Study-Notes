CC ?= gcc
TARGET := dnsrelay
BUILD_DIR := build
SRC_DIR := src

SRCS := $(wildcard $(SRC_DIR)/*.c)
OBJS := $(patsubst $(SRC_DIR)/%.c,$(BUILD_DIR)/%.o,$(SRCS))
CFLAGS := -std=c11 -Wall -Wextra -Wpedantic -O2 -I$(SRC_DIR)

ifeq ($(OS),Windows_NT)
TARGET := dnsrelay.exe
LDLIBS := -lws2_32
MKDIR_BUILD := if not exist "$(BUILD_DIR)" mkdir "$(BUILD_DIR)"
CLEAN_BUILD := if exist "$(BUILD_DIR)" rmdir /S /Q "$(BUILD_DIR)"
CLEAN_TARGET := if exist "$(TARGET)" del /Q "$(TARGET)"
else
LDLIBS :=
MKDIR_BUILD := mkdir -p $(BUILD_DIR)
CLEAN_BUILD := rm -rf $(BUILD_DIR)
CLEAN_TARGET := rm -f $(TARGET)
endif

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(OBJS) -o $@ $(LDLIBS)

$(BUILD_DIR)/%.o: $(SRC_DIR)/%.c
	@$(MKDIR_BUILD)
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	-$(CLEAN_BUILD)
	-$(CLEAN_TARGET)
