CXX = g++
CXXFLAGS = -std=c++17 -Wall -O2
LDFLAGS = -lpcap

all: network_sniffer

network_sniffer: network_sniffer.cpp
	$(CXX) $(CXXFLAGS) -o network_sniffer network_sniffer.cpp $(LDFLAGS)

clean:
	rm -f network_sniffer

