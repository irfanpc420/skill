// SPDX-License-Identifier: (GPL-2.0-only OR MIT)
/* Virtual platform device. No MMIO, real hardware, IRQs or worker threads. */
#include <linux/atomic.h>
#include <linux/device.h>
#include <linux/err.h>
#include <linux/module.h>
#include <linux/platform_device.h>
#include <linux/slab.h>
#include <linux/sysfs.h>

struct pulse_state {
	atomic64_t count;
};

static ssize_t count_show(struct device *dev, struct device_attribute *attr,
			  char *buf)
{
	struct pulse_state *s = dev_get_drvdata(dev);

	return sysfs_emit(buf, "%lld\n", (long long)atomic64_read(&s->count));
}
static DEVICE_ATTR_RO(count);

static ssize_t pulse_store(struct device *dev, struct device_attribute *attr,
			   const char *buf, size_t len)
{
	struct pulse_state *s = dev_get_drvdata(dev);

	if (!((len == 1 && buf[0] == '1') ||
	      (len == 2 && buf[0] == '1' && buf[1] == '\n')))
		return -EINVAL;
	atomic64_inc(&s->count);
	return len;
}
static DEVICE_ATTR_WO(pulse);

static struct attribute *pulse_attrs[] = {
	&dev_attr_count.attr,
	&dev_attr_pulse.attr,
	NULL,
};
static const struct attribute_group pulse_group = {
	.attrs = pulse_attrs,
};

static int pulse_probe(struct platform_device *pdev)
{
	struct pulse_state *s;

	s = devm_kzalloc(&pdev->dev, sizeof(*s), GFP_KERNEL);
	if (!s)
		return -ENOMEM;
	atomic64_set(&s->count, 0);
	platform_set_drvdata(pdev, s);
	return devm_device_add_group(&pdev->dev, &pulse_group);
}

static struct platform_driver pulse_driver = {
	.driver = { .name = "irfan_pulse" },
};
static struct platform_device *pulse_device;

static int __init pulse_init(void)
{
	pulse_device = platform_create_bundle(&pulse_driver, pulse_probe,
					      NULL, 0, NULL, 0);
	return PTR_ERR_OR_ZERO(pulse_device);
}

static void __exit pulse_exit(void)
{
	platform_device_unregister(pulse_device);
	platform_driver_unregister(&pulse_driver);
}

module_init(pulse_init);
module_exit(pulse_exit);
MODULE_DESCRIPTION("Virtual counter for an Android driver development lab");
MODULE_LICENSE("Dual MIT/GPL");
