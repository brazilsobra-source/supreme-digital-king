#include <pcap.h>
#include <iostream>
#include <cstring>

extern "C" {
    void start_sniff(const char* dev) {
        char errbuf[PCAP_ERRBUF_SIZE];
        pcap_t* handle = pcap_open_live(dev, BUFSIZ, 1, 1000, errbuf);
        if (!handle) return;
        pcap_close(handle);
    }
}
