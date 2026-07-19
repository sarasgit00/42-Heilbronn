/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   acquire.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-02 00:25:12 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-02 00:25:12 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	push_request(t_usb *d, int dev_id, t_env *env)
{
	t_ticket	t;

	t.dev_id = dev_id;
	t.req_time = current_time_ms();
	pthread_mutex_lock(&env->lock_state);
	t.expiry = env->dev_list[dev_id - 1].expiry;
	pthread_mutex_unlock(&env->lock_state);
	line_add(&d->wait_line, t, env->config.sched_mode);
}

static int	check_stop(t_usb *d, int dev_id, t_env *env)
{
	int	should_stop;

	pthread_mutex_lock(&env->lock_state);
	should_stop = env->sim_ended;
	pthread_mutex_unlock(&env->lock_state);
	if (should_stop)
	{
		line_cancel(&d->wait_line, dev_id);
		pthread_cond_broadcast(&d->cond);
		pthread_mutex_unlock(&d->lock);
		return (1);
	}
	return (0);
}

static int	try_grant(t_usb *d, int dev_id, t_env *env)
{
	t_ticket	top;
	long long	now;

	(void)env;
	now = current_time_ms();
	if (d->owner_index == 0 && now >= d->cooldown_until
		&& line_first(&d->wait_line, &top) && top.dev_id == dev_id)
	{
		line_remove(&d->wait_line);
		d->owner_index = dev_id;
		pthread_cond_broadcast(&d->cond);
		pthread_mutex_unlock(&d->lock);
		return (1);
	}
	return (0);
}

static void	handle_wait(t_usb *d)
{
	struct timespec	ts;
	long long		cooldown_ms;
	long long		now;

	now = current_time_ms();
	if (d->owner_index == 0 && now < d->cooldown_until)
	{
		cooldown_ms = d->cooldown_until;
		ts.tv_sec = cooldown_ms / 1000;
		ts.tv_nsec = (cooldown_ms % 1000) * 1000000;
		pthread_cond_timedwait(&d->cond, &d->lock, &ts);
	}
	else
		pthread_cond_wait(&d->cond, &d->lock);
}

int	grab_usb(t_usb *d, int dev_id, t_env *env)
{
	pthread_mutex_lock(&d->lock);
	push_request(d, dev_id, env);
	while (1)
	{
		if (check_stop(d, dev_id, env))
			return (0);
		if (try_grant(d, dev_id, env))
			return (1);
		handle_wait(d);
	}
}
